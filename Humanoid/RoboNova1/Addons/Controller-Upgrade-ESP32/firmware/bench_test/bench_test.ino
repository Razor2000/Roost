// RoboNova-1 ESP32 controller: bench test
// Board: Seeed XIAO ESP32-S3 (Arduino IDE: install "esp32" by Espressif, pick "XIAO_ESP32S3")
// Libraries (Library Manager): "Adafruit PWM Servo Driver Library", "Adafruit BNO08x"
//
// Run this on the bench, NOT in the robot, with ONE servo plugged in (TEST_CH below) and
// the servo supply on a current-limited bench supply (6-7 V, 2-3 A).
//
// What it does:
//   1. scans the I2C bus and lists what it finds (expect 0x40, 0x41, 0x4A)
//   2. keeps every servo output OFF (PCA9685 OE high) while it sets up
//   3. puts TEST_CH at its centre pulse, switches outputs on, then sweeps it slowly
//   4. prints roll / pitch from the BNO085 and the battery voltage, and shows them on the LCD

#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>
#include <Adafruit_BNO08x.h>

// ---- pins (see README "Pin map") ----
const int PIN_BATT   = D0;   // battery via 100k / 47k divider
const int PIN_SONAR  = D1;   // MaxSonar EZ1 AN (sonar powered from 3.3 V)
const int PIN_LIGHT  = D2;   // CdS light sensor divider
const int PIN_SHARP  = D3;   // Sharp IR distance sensor output
// D4 = SDA, D5 = SCL (Wire defaults on the XIAO)
const int PIN_LCD_TX = D6;   // serial LCD, 9600 baud, write-only
const int PIN_OE     = D7;   // PCA9685 OE on both boards: HIGH = all servo outputs off
const int PIN_LEDDIST= D8;   // LED-pair distance sensor (analogue)
const int PIN_IR     = D9;   // IR receiver (TSOP38238, 3.3 V)
const int PIN_PIEZO  = D10;  // piezo speaker

const float BATT_DIVIDER = (100.0 + 47.0) / 47.0;

// ---- servos: MR-C3024 channel numbers kept ----
// ch 0-11 -> left board (0x40) outputs 0-11, ch 12-23 -> right board (0x41) outputs 0-11
Adafruit_PWMServoDriver pcaLeft(0x40);
Adafruit_PWMServoDriver pcaRight(0x41);
const int TEST_CH = 6;       // the servo on the bench (6 = left shoulder on the robot)

// roboBASIC position (10-190, 100 = centre) -> pulse width.
// STARTING ASSUMPTION: 10 us per unit (about 1 degree). Check it against roboBASIC
// before converting any moves (README, "Converting the moves").
int posToMicros(int pos) { return 1500 + (pos - 100) * 10; }

void servoWrite(int ch, int pos) {
  int us = posToMicros(constrain(pos, 10, 190));
  if (ch < 12) pcaLeft.writeMicroseconds(ch, us);
  else         pcaRight.writeMicroseconds(ch - 12, us);
}

Adafruit_BNO08x bno;
sh2_SensorValue_t sensorValue;
float roll = 0, pitch = 0;

void enableImu() { bno.enableReport(SH2_GAME_ROTATION_VECTOR, 20000); }  // 50 Hz, no magnetometer

void lcdClear()        { Serial1.write(0xFE); Serial1.write(0x01); delay(5); }
void lcdLine(int line) { Serial1.write(0xFE); Serial1.write(line == 0 ? 0x80 : 0xC0); }

void setup() {
  pinMode(PIN_OE, OUTPUT);
  digitalWrite(PIN_OE, HIGH);              // servos get no pulses until we say so
  Serial.begin(115200);
  delay(1500);
  Serial.println("\nRoboNova ESP32 bench test");

  Serial1.begin(9600, SERIAL_8N1, -1, PIN_LCD_TX);
  lcdClear(); Serial1.print("ESP32 bench test");

  analogReadResolution(12);

  Wire.begin();
  Wire.setClock(400000);
  Serial.print("I2C devices:");
  for (uint8_t a = 1; a < 127; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) { Serial.print(" 0x"); Serial.print(a, HEX); }
  }
  Serial.println();

  for (Adafruit_PWMServoDriver *p : {&pcaLeft, &pcaRight}) {
    p->begin();
    p->setOscillatorFrequency(27000000);   // typical; measure and adjust if pulses are off
    p->setPWMFreq(50);
  }

  if (bno.begin_I2C()) { enableImu(); Serial.println("BNO085 OK"); }
  else                 { Serial.println("BNO085 NOT FOUND"); }

  // Centre the test servo first, THEN switch the outputs on
  servoWrite(TEST_CH, 100);
  delay(50);
  digitalWrite(PIN_OE, LOW);
  tone(PIN_PIEZO, 1047, 150);
  Serial.println("Servo outputs ON");
}

void readImu() {
  if (bno.wasReset()) enableImu();
  while (bno.getSensorEvent(&sensorValue)) {
    if (sensorValue.sensorId != SH2_GAME_ROTATION_VECTOR) continue;
    float w = sensorValue.un.gameRotationVector.real, x = sensorValue.un.gameRotationVector.i,
          y = sensorValue.un.gameRotationVector.j,    z = sensorValue.un.gameRotationVector.k;
    roll  = atan2(2 * (w * x + y * z), 1 - 2 * (x * x + y * y)) * RAD_TO_DEG;
    float s = constrain(2 * (w * y - z * x), -1.0f, 1.0f);
    pitch = asin(s) * RAD_TO_DEG;
  }
}

void loop() {
  static const int sweep[] = {100, 130, 70, 100};
  static int target = 0, pos = 100;
  static unsigned long lastStep = 0, lastPrint = 0;

  readImu();

  if (millis() - lastStep > 30) {          // 1 unit every 30 ms: slow and gentle
    lastStep = millis();
    if (pos == sweep[target]) target = (target + 1) % 4;
    pos += (sweep[target] > pos) ? 1 : -1;
    servoWrite(TEST_CH, pos);
  }

  if (millis() - lastPrint > 250) {
    lastPrint = millis();
    float volts = analogReadMilliVolts(PIN_BATT) / 1000.0 * BATT_DIVIDER;
    Serial.printf("pos %3d (%4d us)  roll %6.1f  pitch %6.1f  batt %4.2f V  sonar %4d  light %4d  sharp %4d\n",
                  pos, posToMicros(pos), roll, pitch, volts,
                  analogRead(PIN_SONAR), analogRead(PIN_LIGHT), analogRead(PIN_SHARP));
    lcdLine(0); Serial1.printf("R%5.1f P%5.1f   ", roll, pitch);
    lcdLine(1); Serial1.printf("Batt %4.2fV p%3d ", volts, pos);
  }
}
