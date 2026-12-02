// RoboNova-1 per-limb current sensing: test and strain-detection demo
// Hardware: the ESP32 controller upgrade (XIAO ESP32-S3 + 2x PCA9685) plus four INA226
// boards with 0.01 ohm shunts at 0x44-0x47 (see README.md).
// Library: "Adafruit PWM Servo Driver Library". The INA226s are read directly (no library).
//
// Start with the robot LYING ON ITS BACK on a towel, or on a stand with its feet clear.
// It holds every servo at roboBASIC position 100 (centre) except where noted: change
// holdPos[] to a pose that suits your robot before switching the outputs on.

#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>

const int PIN_LCD_TX = D6;
const int PIN_OE     = D7;    // PCA9685 OE: HIGH = all outputs off
const int PIN_PIEZO  = D10;

Adafruit_PWMServoDriver pcaLeft(0x40), pcaRight(0x41);

// ---- limbs ----
struct Limb {
  const char *name;
  uint8_t addr;               // INA226 I2C address
  uint8_t ch[5];              // MR-C3024 channel numbers
  uint8_t n;                  // how many channels
  float threshold;            // amps: "blocked" above this for STRAIN_MS
  float amps, volts;
  unsigned long overSince;    // when it went over the threshold (0 = not over)
  unsigned long relaxedAt;    // when it was switched off (0 = active)
};

Limb limbs[] = {
  {"Left arm",  0x44, {6, 7, 8, 9},        4, 2.5},
  {"Right arm", 0x45, {12, 13, 14, 15, 16}, 5, 2.5},
  {"Left leg",  0x46, {0, 1, 2, 3, 4},     5, 5.0},
  {"Right leg", 0x47, {18, 19, 20, 21, 22}, 5, 5.0},
};
const int NLIMBS = 4;
const unsigned long STRAIN_MS = 150;   // how long over the threshold counts as blocked
const unsigned long RELAX_MS  = 2000;  // how long a blocked limb stays limp
const float SHUNT_OHMS = 0.01;

int holdPos[24];                        // last commanded position per channel

int posToMicros(int pos) { return 1500 + (pos - 100) * 10; }   // check: see the ESP32 README
void servoWrite(int ch, int pos) {
  holdPos[ch] = pos;
  int us = posToMicros(constrain(pos, 10, 190));
  if (ch < 12) pcaLeft.writeMicroseconds(ch, us); else pcaRight.writeMicroseconds(ch - 12, us);
}
void servoOff(int ch) {                 // no pulse: the servo goes limp
  if (ch < 12) pcaLeft.setPWM(ch, 0, 4096); else pcaRight.setPWM(ch - 12, 0, 4096);
}

// ---- INA226 ----
void inaWrite(uint8_t addr, uint8_t reg, uint16_t v) {
  Wire.beginTransmission(addr); Wire.write(reg); Wire.write(v >> 8); Wire.write(v & 0xFF);
  Wire.endTransmission();
}
int16_t inaRead(uint8_t addr, uint8_t reg) {
  Wire.beginTransmission(addr); Wire.write(reg); Wire.endTransmission(false);
  Wire.requestFrom(addr, (uint8_t)2);
  if (Wire.available() < 2) return 0;
  return (int16_t)((Wire.read() << 8) | Wire.read());
}
bool inaBegin(uint8_t addr) {
  Wire.beginTransmission(addr);
  if (Wire.endTransmission() != 0) return false;
  inaWrite(addr, 0x00, 0x4527);         // average 16, 1.1 ms conversions, shunt + bus continuous
  return true;
}
void inaUpdate(Limb &l) {
  l.amps  = inaRead(l.addr, 0x01) * 2.5e-6 / SHUNT_OHMS;   // shunt LSB 2.5 uV
  l.volts = (uint16_t)inaRead(l.addr, 0x02) * 1.25e-3;     // bus LSB 1.25 mV
}

void lcd(const char *l1, const char *l2) {
  Serial1.write(0xFE); Serial1.write(0x01); delay(5);
  Serial1.print(l1);
  Serial1.write(0xFE); Serial1.write(0xC0); Serial1.print(l2);
}

void setup() {
  pinMode(PIN_OE, OUTPUT);
  digitalWrite(PIN_OE, HIGH);
  Serial.begin(115200);
  delay(1500);
  Serial1.begin(9600, SERIAL_8N1, -1, PIN_LCD_TX);
  Wire.begin();
  Wire.setClock(400000);

  for (int i = 0; i < NLIMBS; i++) {
    bool ok = inaBegin(limbs[i].addr);
    Serial.printf("%-9s INA226 0x%02X %s\n", limbs[i].name, limbs[i].addr, ok ? "OK" : "NOT FOUND");
  }

  for (Adafruit_PWMServoDriver *p : {&pcaLeft, &pcaRight}) {
    p->begin(); p->setOscillatorFrequency(27000000); p->setPWMFreq(50);
  }
  for (int ch = 0; ch < 24; ch++) holdPos[ch] = 100;
  // Switch each limb on in turn, slowly, so they don't all jump at once
  digitalWrite(PIN_OE, LOW);
  for (int i = 0; i < NLIMBS; i++) {
    for (int k = 0; k < limbs[i].n; k++) servoWrite(limbs[i].ch[k], holdPos[limbs[i].ch[k]]);
    delay(700);
  }
  lcd("Limb current", "watching...");
}

void loop() {
  static unsigned long lastPrint = 0;
  unsigned long now = millis();

  for (int i = 0; i < NLIMBS; i++) {
    Limb &l = limbs[i];
    inaUpdate(l);

    if (l.relaxedAt) {                                   // limp: wait, then restore gently
      if (now - l.relaxedAt > RELAX_MS) {
        for (int k = 0; k < l.n; k++) servoWrite(l.ch[k], holdPos[l.ch[k]]);
        l.relaxedAt = 0;
        l.overSince = 0;
        Serial.printf("%s restored\n", l.name);
      }
      continue;
    }

    if (l.amps > l.threshold) {
      if (!l.overSince) l.overSince = now;
      if (now - l.overSince > STRAIN_MS) {               // blocked: relax this limb
        for (int k = 0; k < l.n; k++) servoOff(l.ch[k]);
        l.relaxedAt = now;
        char line[17];
        snprintf(line, sizeof line, "%.1f A", l.amps);
        String msg = String(l.name) + " blocked";
        lcd(msg.c_str(), line);
        tone(PIN_PIEZO, 440, 300);
        Serial.printf("%s BLOCKED at %.2f A: relaxed for %lu ms\n", l.name, l.amps, RELAX_MS);
      }
    } else {
      l.overSince = 0;
    }
  }

  if (now - lastPrint > 200) {
    lastPrint = now;
    for (int i = 0; i < NLIMBS; i++)
      Serial.printf("%s %5.2f A %4.2f V%s   ", limbs[i].name, limbs[i].amps, limbs[i].volts,
                    limbs[i].relaxedAt ? " (limp)" : "");
    Serial.println();
  }
  delay(20);
}
