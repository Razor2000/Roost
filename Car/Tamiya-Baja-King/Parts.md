# Parts list: the Baja King's on-car ESP32

Everything in the wiring diagram ([`wiring.svg`](wiring.svg); how it goes together:
[`Computer-Control.md`](Computer-Control.md)). **Nothing is bought yet.** Prices are rough UK
guides (2026), not quotes: The Pi Hut, Pimoroni, Cool Components, RobotShop UK and Amazon UK
stock most of it. The car's own parts (R6F, RC4GS V3, TBLE-02S, steering servo, battery) are
already fitted and not listed.

## Electronics

| # | Part | Qty | Rough price | Notes |
|---|---|---|---|---|
| 1 | **ESP32 board, original ESP32 (WROOM-32)**: Espressif ESP32-DevKitC-32E, or a clone | 1 | £8-15 | Must be the original ESP32 (Classic Bluetooth). **Not** an ESP32-S3, C3 or C6 (Bluetooth LE only: `Computer-Control.md`, "Why an original ESP32") |
| 2 | **Pololu 4-Channel RC Servo Multiplexer (Assembled)**, item 2806 | 1 | £18-25 (US$19.95 at Pololu) | Leave its **FAILMODE jumper off**: if channel 3's signal is lost, the receiver drives. Slave (computer) selected above about **1700 µs** on SEL (±64 µs). Powered from the servo rail (2.5-16 V). The kit version (2807) needs soldering |
| 3 | **VL53L5CX 8×8 ToF breakout**: SparkFun Qwiic ToF Imager (SEN-18642) or Pimoroni's VL53L5CX breakout | 1 | £20-30 | Front distance sensor, 3.3 V, I2C 0x29. A Qwiic/STEMMA QT socket saves soldering |
| 4 | **Adafruit BNO085 9-DoF IMU** (4754) | 1 | £20-25 | Heading. I2C 0x4A (its default), STEMMA QT sockets. The same part as the RoboNova's ESP32 upgrade |
| 5 | **5 V 1 A buck regulator**: Pololu D24V10F5 | 1 | £5-10 | Feeds the ESP32's 5V pin from the battery (6.6-8.4 V in). Not from the ESC's BEC |
| 6 | **Level shifter, BSS138 type** (e.g. SparkFun BOB-12009), **or a 1 kΩ resistor** | 1 | £1-4 | For channel 3 into GPIO34. Measure the R6F's signal first: at 3.3 V the resistor is enough |
| 7 | **Resistors, 100 kΩ and 47 kΩ**, ¼ W | 1 each | pence | The battery divider into GPIO35 (8.4 V reads 2.7 V) |
| 8 | **Inline fuse holder and a 1 A fuse** (mini blade or 5×20 mm) | 1 | £2-4 | In the logic branch only (the ESP32 and sensors draw well under 0.5 A); the ESC keeps its own leads |
| 9 | **Small switch**, 1 A or more (mini rocker or slide) | 1 | £1-2 | Switches the logic branch on its own |

## Leads and connectors

| # | Part | Qty | Rough price | Notes |
|---|---|---|---|---|
| 10 | **Battery Y-harness** matching the car's battery plug (Tamiya, or whatever's fitted) | 1 | £3-6 | One side to the TBLE-02S as now, one to the fuse and switch for the logic branch. Or solder a short tap into a spare plug |
| 11 | **Servo leads, female-female** (JR/Futaba 3-pin), 10-15 cm | 3 | £3-5 for a pack | R6F ch1 → mux M1, ch2 → M2, ch3 → SEL (the receiver and the mux both have male pins). The steering servo and the ESC plug straight into the mux's outputs |
| 12 | **Servo Y-lead** (splitter) | 1 | £2 | On channel 3: one leg to the mux's SEL, one to the resistor or level shifter for GPIO34 |
| 13 | **Jumper wires, female-female (Dupont)**, 10-20 cm | 1 pack | £3 | ESP32 → mux slave inputs S1, S2 (signal only) and a ground; channel 3 → GPIO34; the divider → GPIO35 |
| 14 | **Qwiic / STEMMA QT cables**: one Qwiic-to-female-Dupont (ESP32 to the first sensor), one Qwiic-to-Qwiic (sensor to sensor) | 2 | £2-4 | 3.3 V, GND, SDA 21, SCL 22 |
| 15 | **Hook-up wire** (22 AWG, red and black) and **heat-shrink** | some | £5 | The 5 V branch |

## Mounting and safety

| # | Part | Qty | Rough price | Notes |
|---|---|---|---|---|
| 16 | **A mounting plate**: 2-3 mm ABS or polycarbonate sheet, or printed (PETG) | 1 | £3-5 | Over the chassis, under the body. The VL53L5CX at the front, about 10 cm up, looking level; the BNO085 flat and away from the motor |
| 17 | **M3 nylon standoffs and screws**, cable ties, double-sided foam tape or hook-and-loop | some | £5 | The ESP32, mux and regulator on the plate; leads tied clear of the shafts and wheels |
| 18 | **A soft front bumper** (foam) | 1 | £2 | Hazard R4 |
| 19 | **A car stand** (any block that lifts the wheels clear) | 1 | £0-10 | For the first power-up and every flash (`Computer-Control.md`) |

**Total:** roughly **£100-160**, most of it items 2-4.

## Before buying

- The **R6F's signal level** on channel 3 (a multimeter on the signal pin, switch at each end, or
  a scope): it decides item 6.
- The **battery plug** on the car: it decides item 10.
- Whether the **TBLE-02S stops** when its signal stops (no pulses): with the ESP32 silent while
  channel 3 says computer, the multiplexer passes no pulses, so the car relies on the ESC
  stopping (`Computer-Control.md`, First power-up, step 2).
