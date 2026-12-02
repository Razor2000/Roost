// RoboNova Mk II: Feetech STS3215 bus-servo bench test
// Board: Seeed XIAO ESP32-S3 + a Feetech/Waveshare bus-servo adapter (UART to the servos'
// half-duplex bus). Library: "SCServo" (Feetech / Waveshare, class SMS_STS).
//
// Commands over USB serial (115200):
//   s   scan the bus and list every servo with its readings
//   t   TEACH: torque off on all servos, then print their positions as you move the limbs
//   h   HOLD: torque on at the current positions (nothing jumps)
//   c   COLLISION demo on TEST_ID: sweeps slowly; stops and relaxes if it meets resistance
//
// Units: position 0-4095 (2048 = centre, 0.088 degrees per step). Current: raw x 6.5 mA
// (Feetech's STS register unit; check against a meter on your first servo).

#include <SCServo.h>

const int PIN_BUS_RX = D7;
const int PIN_BUS_TX = D6;
const int PIN_PIEZO  = D10;
const int MAX_ID     = 30;
const int TEST_ID    = 7;         // = RoboNova channel 6, left shoulder (ID = channel + 1, see README)

const float MA_PER_UNIT   = 6.5;
const int   COLLIDE_MA    = 700;  // "blocked" above this...
const int   COLLIDE_MS    = 100;  // ...for this long

SMS_STS st;
bool present[MAX_ID + 1];

void scan() {
  Serial.println("ID   pos   deg   load  mA     V    degC");
  for (int id = 1; id <= MAX_ID; id++) {
    present[id] = (st.Ping(id) != -1);
    if (!present[id]) continue;
    int pos = st.ReadPos(id);
    Serial.printf("%2d  %4d  %5.1f  %4d  %4.0f  %4.1f  %3d\n", id, pos, (pos - 2048) * 0.088,
                  st.ReadLoad(id), st.ReadCurrent(id) * MA_PER_UNIT,
                  st.ReadVoltage(id) / 10.0, st.ReadTemper(id));
  }
}

void teach() {
  for (int id = 1; id <= MAX_ID; id++) if (present[id]) st.EnableTorque(id, 0);
  Serial.println("Torque OFF. Move the limbs; positions print below. Send any key to stop.");
  while (!Serial.available()) {
    for (int id = 1; id <= MAX_ID; id++) if (present[id]) Serial.printf("%d:%d ", id, st.ReadPos(id));
    Serial.println();
    delay(300);
  }
  while (Serial.available()) Serial.read();
}

void hold() {
  for (int id = 1; id <= MAX_ID; id++) {
    if (!present[id]) continue;
    int pos = st.ReadPos(id);
    st.WritePosEx(id, pos, 200, 20);      // goal = where it already is
    st.EnableTorque(id, 1);
  }
  Serial.println("Torque ON at current positions.");
}

// Sweep TEST_ID slowly between two angles. Put a finger (gently) or a soft object in its way.
void collisionDemo() {
  if (!present[TEST_ID]) { Serial.println("TEST_ID not found: run 's' first"); return; }
  const int targets[] = {2048 + 400, 2048 - 400, 2048};
  st.EnableTorque(TEST_ID, 1);
  for (int t : targets) {
    st.WritePosEx(TEST_ID, t, 300, 20);   // slow
    unsigned long overSince = 0, start = millis();
    while (millis() - start < 4000) {
      int pos = st.ReadPos(TEST_ID);
      float ma = abs(st.ReadCurrent(TEST_ID)) * MA_PER_UNIT;
      if (ma > COLLIDE_MA) {
        if (!overSince) overSince = millis();
        if (millis() - overSince > COLLIDE_MS) {
          st.WritePosEx(TEST_ID, pos, 300, 20);   // stop where it is...
          delay(50);
          st.EnableTorque(TEST_ID, 0);            // ...and go limp
          tone(PIN_PIEZO, 440, 300);
          Serial.printf("BLOCKED at %d (%.1f deg), %.0f mA: relaxed\n", pos, (pos - 2048) * 0.088, ma);
          return;
        }
      } else overSince = 0;
      if (abs(pos - t) < 10) break;
      delay(10);
    }
  }
  Serial.println("Sweep finished with nothing in the way.");
}

void setup() {
  Serial.begin(115200);
  delay(1500);
  Serial1.begin(1000000, SERIAL_8N1, PIN_BUS_RX, PIN_BUS_TX);   // STS default: 1 Mbit/s
  st.pSerial = &Serial1;
  Serial.println("\nRoboNova Mk II bus-servo test: s = scan, t = teach, h = hold, c = collision demo");
  scan();
}

void loop() {
  if (!Serial.available()) return;
  char c = Serial.read();
  if (c == 's') scan();
  else if (c == 't') teach();
  else if (c == 'h') hold();
  else if (c == 'c') collisionDemo();
}
