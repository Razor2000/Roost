// Tamiya Baja King: the on-car ESP32 driver (route 3: ../../../Computer-Control.md)
//
// STATUS: written 2026-11-16, NOT compiled or run yet. Bench-test it with the car on a stand
// (wheels off the ground) before anything else: ../../../Computer-Control.md, "First power-up".
//
// Board: an ORIGINAL ESP32 (ESP32-WROOM-32, e.g. an ESP32 DevKitC): it has Classic Bluetooth,
// which the Control Room's Web Serial needs (the ESP32-S3 and C3 only have Bluetooth LE).
// Arduino IDE: "esp32" by Espressif, version 3.x; board "ESP32 Dev Module".
// Libraries (Library Manager): "ESP32Servo" (Kevin Harrington), "Adafruit BNO08x",
// "SparkFun VL53L5CX Arduino Library".
//
// It speaks the mapping protocol (Software/Mapping/rnmap/protocol.py), like the RoboNova's
// Mapping-Robot.bas: one letter in; for a move "M <letter>", "B" if it was blocked, then the
// readings ("H <heading>", "R <angle> <cm>" x 8, "V <raw>"), then "D". Letters are the ones in
// ../../../baja-king.json (Software/Mapping test_car_driver.py checks they match).
//
// SAFETY (../../../Computer-Control.md, Development/Hazard-Log.md R1-R4):
//  - the RC multiplexer gives the car to the hand transmitter whenever its channel 3 switch says
//    so; this sketch also reads channel 3 and refuses moves in hand mode;
//  - every move is one timed step, then throttle neutral: nothing keeps driving;
//  - throttle is capped (THROTTLE_SPAN_US) to a crawl;
//  - a task watchdog restarts the ESP32 if it hangs (its servo pulses stop while it restarts);
//  - forward moves are refused when something is closer than STOP_CM, and cut short below
//    EMERGENCY_CM.

#include <BluetoothSerial.h>
#include <Wire.h>
#include <ESP32Servo.h>
#include <Adafruit_BNO08x.h>
#include <SparkFun_VL53L5CX_Library.h>
#include <esp_task_wdt.h>

// ---- pins (Computer-Control.md, "Wiring") ----
const int PIN_STEER = 25;     // to the multiplexer's computer input 1 (steering)
const int PIN_THROTTLE = 26;  // to the multiplexer's computer input 2 (throttle, the TBLE-02S)
const int PIN_CH3 = 34;       // the R6F's channel 3 (hand/computer switch), through a level shifter
const int PIN_BATT = 35;      // battery through a 100k / 47k divider
// I2C: SDA 21, SCL 22 (the ESP32 defaults): VL53L5CX (0x29) and BNO085 (0x4A)

// ---- calibrate these on the stand (Computer-Control.md, "Calibration") ----
const int STEER_CENTRE_US = 1500;    // wheels straight
const int STEER_SPAN_US = 400;       // full lock either way (1100-1900 us)
const bool STEER_REVERSED = false;   // true if "left" turns the wheels right
const int THROTTLE_NEUTRAL_US = 1500;
const int THROTTLE_SPAN_US = 120;    // the CAP: full move throttle = neutral +/- this (a crawl)
const bool THROTTLE_REVERSED = false;  // true if "forward" drives it backwards
const bool REVERSE_NEEDS_BRAKE_FIRST = true;  // many car ESCs: brake, neutral, then reverse
const int CH3_COMPUTER_ABOVE_US = 1800;       // channel 3 above this = the computer drives: above the
                                              // multiplexer's own switch-over (about 1700 us, +/-64 us),
                                              // so the ESP32 never thinks it drives while the mux says hand
const float BATT_DIVIDER = (100.0 + 47.0) / 47.0;

// ---- the distance sensor and heading ----
const int STOP_CM = 30;        // a forward move is refused if anything ahead is closer
const int EMERGENCY_CM = 12;   // a forward move stops at once if anything gets this close
const bool ZONES_MIRRORED = false;  // true if a hand on the LEFT shows up on the right zones
const float START_HEADING_DEG = 0;  // the arena's start heading (arena E: 0; Course 1: 90)
const float YAW_SIGN = 1;      // -1 if turning left makes the reported heading go down

// ---- the moves: same letters and roles as ../../../baja-king.json ----
struct Move {
  char letter;
  float steer;     // -1 full right .. +1 full left
  float throttle;  // -1 full (capped) reverse .. +1 full (capped) forward
  int ms;          // how long the throttle is held
};
const Move MOVES[] = {
  {'F', 0.0, 1.0, 600},   // forward
  {'B', 0.0, -1.0, 600},  // reverse
  {'L', 1.0, 1.0, 600},   // forward_left
  {'R', -1.0, 1.0, 600},  // forward_right
  {'Z', 1.0, -1.0, 600},  // reverse_left
  {'C', -1.0, -1.0, 600}, // reverse_right
  {'P', 0.0, 0.0, 200},   // stop (stays put)
};
const char SCAN = 'G', STOP = 'X', HEADER = '?';

// ---- zone angles: one row of 8, like the simulator's tof8 kit (Software/Mapping/rnmap/sim.py) ----
float zoneAngle(int i) { return -22.5 + 45.0 * i / 7; }   // degrees, + = left

BluetoothSerial bt;
Servo steer, throttle;
Adafruit_BNO08x imu;
SparkFun_VL53L5CX tof;
VL53L5CX_ResultsData tofData;
bool imuOk = false, tofOk = false;
float yaw0 = 0, yawNow = 0;
int zoneCm[8];

int clampUs(int us) { return us < 1000 ? 1000 : us > 2000 ? 2000 : us; }
void setSteer(float s) {
  steer.writeMicroseconds(clampUs(STEER_CENTRE_US + (STEER_REVERSED ? -1 : 1) * (int)(s * STEER_SPAN_US)));
}
void setThrottle(float t) {
  throttle.writeMicroseconds(clampUs(THROTTLE_NEUTRAL_US + (THROTTLE_REVERSED ? -1 : 1) * (int)(t * THROTTLE_SPAN_US)));
}
void neutral() { setThrottle(0); setSteer(0); }

// a wait that keeps the watchdog fed and the IMU read
void waitMs(int ms) {
  unsigned long end = millis() + ms;
  while ((long)(end - millis()) > 0) { esp_task_wdt_reset(); readImu(); delay(5); }
}

bool computerDrives() {
  unsigned long us = pulseIn(PIN_CH3, HIGH, 30000);   // 0 when there's no signal: hand (safe)
  return us > (unsigned long)CH3_COMPUTER_ABOVE_US && us < 2200;
}

// ---- sensors ----
void readImu() {
  if (!imuOk) return;
  sh2_SensorValue_t v;
  while (imu.getSensorEvent(&v)) {
    if (v.sensorId != SH2_GAME_ROTATION_VECTOR) continue;
    float r = v.un.gameRotationVector.real, i = v.un.gameRotationVector.i;
    float j = v.un.gameRotationVector.j, k = v.un.gameRotationVector.k;
    yawNow = atan2(2 * (r * k + i * j), 1 - 2 * (j * j + k * k)) * 180.0 / PI;
  }
}
float heading() {
  float h = START_HEADING_DEG + YAW_SIGN * (yawNow - yaw0);
  while (h > 180) h -= 360;
  while (h <= -180) h += 360;
  return h;
}
// the middle two rows of the 8x8 grid, nearest valid target per column; -1 = nothing in range
bool readZones(int waitMs_) {
  for (int i = 0; i < 8; i++) zoneCm[i] = -1;
  if (!tofOk) return false;
  unsigned long end = millis() + waitMs_;
  while (!tof.isDataReady()) {
    if ((long)(end - millis()) <= 0) return false;
    esp_task_wdt_reset(); delay(2);
  }
  if (!tof.getRangingData(&tofData)) return false;
  for (int col = 0; col < 8; col++) {
    int best = -1;
    for (int row = 3; row <= 4; row++) {
      int z = row * 8 + col, st = tofData.target_status[z];
      if (st != 5 && st != 9) continue;          // 5 and 9: a valid range
      int cm = tofData.distance_mm[z] / 10;
      if (best < 0 || cm < best) best = cm;
    }
    // zone 0 of the grid is on the sensor's right as it looks out (check: ZONES_MIRRORED)
    int i = ZONES_MIRRORED ? 7 - col : col;
    zoneCm[i] = best;
  }
  return true;
}
int frontClearCm() {   // the nearest thing in the middle four zones (about +/-13 degrees)
  int m = 999;
  for (int i = 2; i <= 5; i++) if (zoneCm[i] >= 0 && zoneCm[i] < m) m = zoneCm[i];
  return m;
}

// ---- replies ----
void sense(Stream& out) {
  readImu();
  if (imuOk) out.printf("H %.1f\n", heading());
  readZones(200);
  for (int i = 0; i < 8; i++) out.printf("R %g %d\n", zoneAngle(i), zoneCm[i]);
  int raw = (int)(analogReadMilliVolts(PIN_BATT) / 1000.0 * BATT_DIVIDER * 25.6);  // Control Room: volts = 10 x raw / 256
  out.printf("V %d\n", raw);
}
void header(Stream& out) {
  readImu(); yaw0 = yawNow;                       // heading counts from here
  out.println("S ray 0 5 400");                   // a VL53L5CX row: rays, 5-400 cm (as tof8)
}

void runMove(const Move& m, Stream& out) {
  if (!computerDrives()) {                        // the hand transmitter has it: do nothing
    out.println("I hand control: switch channel 3 to the computer");
    out.println("D");
    return;
  }
  bool blocked = false;
  if (m.throttle > 0) {                           // forward: look first
    readZones(200);
    blocked = frontClearCm() < STOP_CM;
  }
  if (!blocked && m.throttle != 0) {
    if (m.throttle < 0 && REVERSE_NEEDS_BRAKE_FIRST) {
      setThrottle(-0.5); waitMs(150);             // brake
      setThrottle(0); waitMs(150);                // neutral: now reverse is allowed
    }
    setSteer(m.steer); waitMs(150);               // wheels round before it moves
    setThrottle(m.throttle);
    unsigned long end = millis() + m.ms;
    while ((long)(end - millis()) > 0) {
      esp_task_wdt_reset(); readImu();
      if (!computerDrives()) break;               // handed back mid-move
      if (m.throttle > 0 && readZones(30) && frontClearCm() < EMERGENCY_CM) { blocked = true; break; }
    }
    setThrottle(0); waitMs(300);                  // neutral, then let it roll to a stop
    setSteer(0);
  } else {
    waitMs(m.ms);
  }
  out.printf("M %c\n", m.letter);
  if (blocked) out.println("B");
  sense(out);
  out.println("D");
}

void handle(char c, Stream& out) {
  if (c == STOP) { neutral(); return; }           // ALL OFF: no reply (the app doesn't wait)
  if (c == HEADER) { header(out); return; }
  if (c == SCAN) { sense(out); out.println("D"); return; }
  for (const Move& m : MOVES) if (m.letter == c) { runMove(m, out); return; }
  // anything else (a newline, a typo) is ignored
}

void setup() {
  Serial.begin(115200);
  steer.setPeriodHertz(50); throttle.setPeriodHertz(50);
  steer.attach(PIN_STEER, 1000, 2000); throttle.attach(PIN_THROTTLE, 1000, 2000);
  neutral();                                      // first pulses: straight, throttle neutral
  pinMode(PIN_CH3, INPUT);
  analogSetPinAttenuation(PIN_BATT, ADC_11db);

  Wire.begin();
  Wire.setClock(400000);
  imuOk = imu.begin_I2C(0x4A) && imu.enableReport(SH2_GAME_ROTATION_VECTOR, 20000);
  tofOk = tof.begin();                            // uploads the sensor's firmware: a few seconds
  if (tofOk) { tof.setResolution(8 * 8); tof.setRangingFrequency(15); tof.startRanging(); }

  // the watchdog starts once the slow set-up is done: from here a hang restarts it within 2 s
  esp_task_wdt_config_t wdt = {.timeout_ms = 2000, .idle_core_mask = 0, .trigger_panic = true};
  esp_task_wdt_reconfigure(&wdt);
  esp_task_wdt_add(NULL);
  bt.begin("BajaKing");
  Serial.printf("Baja King driver: IMU %s, ToF %s, Bluetooth 'BajaKing'\n", imuOk ? "ok" : "MISSING", tofOk ? "ok" : "MISSING");
}

void loop() {
  esp_task_wdt_reset();
  readImu();
  if (bt.available()) handle((char)bt.read(), bt);
  if (Serial.available()) handle((char)Serial.read(), Serial);   // the same protocol over USB, for the bench
  delay(2);
}
