// HSR-8498HB position read-back (Hitec HMI "extended pulse" mode): bench test
// Board: Seeed XIAO ESP32-S3. No libraries.
//
// Wiring (ONE servo, on the bench):
//   servo signal ── D2, plus a 4.7 k pull-up from D2 to 3.3 V
//   servo +      ── 6-7 V bench supply (current-limited), servo − ── supply − ── ESP32 GND
//
// How a read works (see README.md):
//   A  drive high 50 us     B  drive low 10 us, then release (pull-up holds it high)
//   C  servo pulls low ~125 us
//   D  servo releases: high for 550-2450 us = the position pulse  <- measured here
//   E  servo pulls low ~250 us      F  we take the line back and hold it low
// The servo's motor is off during the read, so it can be moved by hand.
//
// Serial commands (115200): r = read once, m = monitor (teach) on/off, h = hold at the
// last reading, c = centre (1500 us), + / - = nudge 10 us.

const int PIN_SERVO = D2;

int  holdUs   = 0;        // 0 = not holding (no pulses sent)
bool monitor  = false;

// Wait until the line reaches `level`, up to `timeoutUs`. Returns the time it got there,
// or -1 on timeout.
static inline int64_t waitFor(int level, int64_t start, int64_t timeoutUs) {
  while (digitalRead(PIN_SERVO) != level) {
    if (esp_timer_get_time() - start > timeoutUs) return -1;
  }
  return esp_timer_get_time();
}

// Returns the position pulse width in microseconds, or a negative error code.
int readPositionUs() {
  int result;
  noInterrupts();
  pinMode(PIN_SERVO, OUTPUT);
  digitalWrite(PIN_SERVO, HIGH);          // A
  delayMicroseconds(50);
  digitalWrite(PIN_SERVO, LOW);           // B
  delayMicroseconds(10);
  pinMode(PIN_SERVO, INPUT);              // release: the external pull-up takes over

  int64_t t0 = esp_timer_get_time();
  int64_t tC = waitFor(LOW, t0, 400);     // C: servo pulls low
  int64_t tD = (tC < 0) ? -1 : waitFor(HIGH, tC, 400);   // D starts
  int64_t tE = (tD < 0) ? -1 : waitFor(LOW, tD, 3000);   // D ends (E starts)
  if (tC < 0)      result = -1;           // servo never answered
  else if (tD < 0) result = -2;           // stuck low
  else if (tE < 0) result = -3;           // stuck high
  else             result = (int)(tE - tD);

  pinMode(PIN_SERVO, OUTPUT);             // F: hold low again
  digitalWrite(PIN_SERVO, LOW);
  interrupts();
  delayMicroseconds(300);                 // let the servo finish E
  return result;
}

void sendPulse(int us) {                  // one normal position pulse
  digitalWrite(PIN_SERVO, HIGH);
  delayMicroseconds(us);
  digitalWrite(PIN_SERVO, LOW);
}

void report(int us) {
  if (us < 0) {
    const char *why = us == -1 ? "no answer (check 3.3 V pulses / pull-up / power)"
                    : us == -2 ? "line stuck low" : "line stuck high";
    Serial.printf("read failed: %s\n", why);
    return;
  }
  float deg = (us - 1500) / 10.0;
  float rb  = 100 + (us - 1500) / 10.0;   // roboBASIC units, if 10 us per unit holds
  Serial.printf("pulse %4d us   angle %+6.1f deg   roboBASIC %5.1f\n", us, deg, rb);
}

void setup() {
  pinMode(PIN_SERVO, OUTPUT);
  digitalWrite(PIN_SERVO, LOW);           // idle low, as the MR-C3024 does
  Serial.begin(115200);
  delay(1500);
  Serial.println("\nHSR-8498HB HMI read test: r = read, m = monitor, h = hold, c = centre, +/- = nudge");
}

void loop() {
  static uint32_t lastPulse = 0, lastRead = 0;
  static int lastUs = 1500;

  if (Serial.available()) {
    char c = Serial.read();
    if (c == 'r') { int us = readPositionUs(); report(us); if (us > 0) lastUs = us; }
    else if (c == 'm') { monitor = !monitor; holdUs = 0;
                         Serial.println(monitor ? "Monitor ON: move the servo by hand" : "Monitor OFF"); }
    else if (c == 'h') { holdUs = lastUs; monitor = false; Serial.printf("Holding at %d us\n", holdUs); }
    else if (c == 'c') { holdUs = 1500; monitor = false; Serial.println("Centre: 1500 us"); }
    else if (c == '+' && holdUs) { holdUs = min(holdUs + 10, 2400); Serial.printf("%d us\n", holdUs); }
    else if (c == '-' && holdUs) { holdUs = max(holdUs - 10, 600);  Serial.printf("%d us\n", holdUs); }
  }

  if (monitor && millis() - lastRead > 200) {   // 5 reads a second
    lastRead = millis();
    int us = readPositionUs();
    report(us);
    if (us > 0) lastUs = us;
  }

  if (holdUs && millis() - lastPulse >= 20) {   // 50 Hz position pulses while holding
    lastPulse = millis();
    sendPulse(holdUs);
  }
}
