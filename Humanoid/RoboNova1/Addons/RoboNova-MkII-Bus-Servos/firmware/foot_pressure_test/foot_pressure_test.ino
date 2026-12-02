// RoboNova Mk II: foot pressure sensors (4 FSRs per foot, one ADS1115 per foot)
// Board: Seeed XIAO ESP32-S3. Library: "Adafruit ADS1X15".
//
// Wiring per FSR: 3.3 V -> FSR -> ADS input, and 10 k from that input to GND.
// ADS1115 addresses: left foot 0x48 (ADDR to GND), right foot 0x49 (ADDR to VDD).
// Inputs: A0 toe-left, A1 toe-right, A2 heel-left, A3 heel-right (of that foot).
//
// Prints, about 100 times a second:
//   - each foot's load (in raw "force units" until you calibrate with known weights)
//   - each foot's centre of pressure (CoP) in mm from the foot's centre
//   - whether each foot is on the ground, and the left/right weight split
// and shows the split and CoPs on the serial LCD.

#include <Wire.h>
#include <Adafruit_ADS1X15.h>

const int PIN_LCD_TX = D6;
const float VCC      = 3.3;
const float R_PD     = 10000.0;          // pull-down resistor, ohms

// FSR positions on the foot (mm, x forward, y left): match MkII-Foot.scad fsr_x / fsr_y
const float FX[4] = {32, 32, -32, -32};
const float FY[4] = {17, -17, 17, -17};

// Per-sensor calibration: force units -> grams. 1.0 until calibrated (see README).
float CAL_L[4] = {1, 1, 1, 1};
float CAL_R[4] = {1, 1, 1, 1};
const float CONTACT = 50.0;              // force units: "foot is on the ground" above this

Adafruit_ADS1115 adsL, adsR;

struct Foot { float f[4], total, copX, copY; bool down; };
Foot left, right;

// FSR conductance is roughly proportional to force, so use it as the force measure.
float forceUnits(Adafruit_ADS1115 &ads, int ch) {
  float v = ads.computeVolts(ads.readADC_SingleEnded(ch));
  if (v < 0.01) return 0;
  if (v > VCC - 0.01) v = VCC - 0.01;
  float r_fsr = R_PD * (VCC - v) / v;    // ohms
  return 1e6 / r_fsr;                     // microsiemens
}

void readFoot(Adafruit_ADS1115 &ads, const float *cal, Foot &ft) {
  ft.total = ft.copX = ft.copY = 0;
  for (int i = 0; i < 4; i++) {
    ft.f[i] = forceUnits(ads, i) * cal[i];
    ft.total += ft.f[i];
    ft.copX += ft.f[i] * FX[i];
    ft.copY += ft.f[i] * FY[i];
  }
  ft.down = ft.total > CONTACT;
  if (ft.total > 1) { ft.copX /= ft.total; ft.copY /= ft.total; }
}

void setup() {
  Serial.begin(115200);
  delay(1500);
  Serial1.begin(9600, SERIAL_8N1, -1, PIN_LCD_TX);
  Wire.begin();
  Wire.setClock(400000);
  bool okL = adsL.begin(0x48), okR = adsR.begin(0x49);
  Serial.printf("Left foot ADS1115 %s, right foot %s\n", okL ? "OK" : "NOT FOUND", okR ? "OK" : "NOT FOUND");
  for (Adafruit_ADS1115 *a : {&adsL, &adsR}) {
    a->setGain(GAIN_ONE);                 // +-4.096 V range covers 0-3.3 V
    a->setDataRate(RATE_ADS1115_860SPS);
  }
}

void loop() {
  static unsigned long lastLcd = 0;
  readFoot(adsL, CAL_L, left);
  readFoot(adsR, CAL_R, right);

  float both = left.total + right.total;
  int pctL = both > 1 ? (int)(100 * left.total / both + 0.5) : 0;

  Serial.printf("L %s %6.0f [%5.0f %5.0f %5.0f %5.0f] CoP %+5.1f,%+5.1f   "
                "R %s %6.0f [%5.0f %5.0f %5.0f %5.0f] CoP %+5.1f,%+5.1f   split %d/%d\n",
                left.down ? "DOWN" : "up  ", left.total, left.f[0], left.f[1], left.f[2], left.f[3], left.copX, left.copY,
                right.down ? "DOWN" : "up  ", right.total, right.f[0], right.f[1], right.f[2], right.f[3], right.copX, right.copY,
                pctL, both > 1 ? 100 - pctL : 0);

  if (millis() - lastLcd > 250) {
    lastLcd = millis();
    Serial1.write(0xFE); Serial1.write(0x80);
    Serial1.printf("L%3d%% R%3d%%     ", pctL, both > 1 ? 100 - pctL : 0);
    Serial1.write(0xFE); Serial1.write(0xC0);
    Serial1.printf("x%+3.0f %+3.0f mm   ", left.copX, right.copX);   // toe(+)/heel(-) per foot
  }
}
