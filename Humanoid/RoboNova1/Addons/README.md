# RoboNova-1 add-ons

Collected 2026-11-08 from your CDs, Hitec's archived sites (robonova.com, robonova.de),
David Buckley's pages and the old community forums. Hitec stopped making these years ago,
so treat this as a guide to what to look for secondhand, or to build yourself.

**For the obstacle-course and mapping mission**, `..\Mission\Addons.md` ranks these by how
much each one helps, stage by stage, with modern parts (ESP32, IMU, ToF, LiDAR) alongside.

**Your robot** has an LCD, tilt sensor, three distance sensors (chest MaxSonar, shoulder LED
pair, Sharp on the dart launcher), a light sensor, a Hitec grip on the left hand and a
spring-loaded dart launcher on the right grip servo, all fitted by the previous owner (since 2026-11-29: a grip on
each hand, the dart launcher and its Sharp off; the Bluetooth module back on 2026-11-30). See
`..\Docs\Previous-Owner-Robot.md` and `Dart-Launcher\`.

Each add-on has its own folder with a README and, for the parts a variant can be built from, an
`addon.json` (the format: `../../../Software/addons.py`; the variants: `../variants.json`),
with its specs, wiring, roboBASIC code, sources and any
manuals or photos that survived:

| Folder | Add-on | Connects to | Docs saved here |
|---|---|---|---|
| [Gyro](Gyro/) | Hitec HG-R01, GWS PG-03, Kondo KRG-1, Multiplex PK-3 (two in the gyros-head variant; two PG-03s here, not fitted) | 2 AD ports per gyro | `addon.json`, wiring drawing, 3 photos, PG-03 sheet, full gyro how-to PDF |
| [IR-Distance-Sensor](IR-Distance-Sensor/) | Hitec/Multiplex sensor (Sharp GP2D12) | 1 AD port | official PDF sheet + 2 obstacle-avoiding walk programs |
| [IR-Distance-Long-Range](IR-Distance-Long-Range/) | Sharp GP2Y0A02YK0F, 20-150 cm (the maintainer's own) | 1 AD port (a `pin` setting, default AD6) | `addon.json`, wiring drawing |
| [Sonar-MaxSonar-EZ1](Sonar-MaxSonar-EZ1/) | Robonova MaxSonar EZ1 | 1 AD port (a `pin` setting, default AD3) | MaxBotix datasheet |
| [Tilt-Sensor](Tilt-Sensor/) | Hitec tilt sensor + DIY version | AD0 (a `pin` setting) | Hitec spec sheet + 3 photos |
| [Accelerometer](Accelerometer/) | Robonova 2-axis accelerometer #136064 | 2 AD ports | Hitec manual |
| [LCD-Display](LCD-Display/) | SparkFun serial LCD (**fitted to your robot**; `on_robot` false: held off it) | LCD port | i-Bot firmware, RoboFlash, I2C examples |
| [Low-Sensors](Low-Sensors/) | Two low short-range Sharp IRs, for obstacles the head looks over (and the low ToF, compared) | AD4, AD5 (or I2C) | README: parts, mounting, simulated results on Course 1 |
| [Low-ToF](Low-ToF/) | A low 8-zone VL53L5CX ToF, read by the ESP32 head, for obstacles the head looks over (simulated to 1.5 m) | I2C (on the ESP32 head) | README |
| [Light-Sensor](Light-Sensor/) | Hitec light sensor | 1 AD port (default AD2) | README, wiring drawing |
| [LED-Pair](LED-Pair/) | The previous owner's homemade IR distance sensor | 1 AD port (default AD1) | README, wiring drawing |
| [Sound-Sensor](Sound-Sensor/) | Hitec sound sensor | 1 AD port | README only |
| [Bluetooth](Bluetooth/) | Hitec/Multiplex module (Promi-ESD) + **Bluetooth Controller gamepad #136067** | ERX/ETX | guide, manual, setup tool (from CD2), bluetooth.bas, gamepad manual, **photos of the module fitted and wired**, wiring drawings for a USB-TTL adapter or an HC-05 in its place |
| [RC-Receiver](RC-Receiver/) | Hitec HFS-R01, or any 4+ ch receiver | ERX/ETX or AD ports | RC template + notes PDF |
| [Extra-Servos](Extra-Servos/) | **Start here for any servo add-on:** spare channels, code, cautions | channels 5, 9-11, 15-17, 23 | README only |
| [Gripper-Hands](Gripper-Hands/) | Hitec Robonova Grip L/R #138080 (1 HSR-8498HB per hand) + DIY | channels 9 + 15 | Hitec manual |
| [Dart-Launcher](Dart-Launcher/) | Owner-built spring-loaded launcher for rigid printed darts, in place of the right thumb (**fitted to your robot**) | channel 16 (trigger) + 15 (aim) | README: what the program does, search results |
| [Head-Pan-Tilt](Head-Pan-Tilt/) | Owner-built turning head (HSR-8498HB or Lynx pan/tilt) | 1-2 spare channels | README only |
| [Speech-Module](Speech-Module/) | Quadravox QV306M1 sound chip (*ROBOT* magazine mod); Devantech SP03 | ETX/ERX + AD5 + servo socket for power; I2C | SP03 code + photo |
| [Compass-CMPS03](Compass-CMPS03/) | Devantech CMPS03 compass; its successor the **CMPS14** recommended for a turning-head variant (gyros-head), with alternatives (a CMPS14 here, not fitted) | I2C (2 I/O pins: PWM0 + PWM1) | roboBASIC code, notes, wiring drawing |
| [Voice-Recognition-VRbot](Voice-Recognition-VRbot/) | Veear VRbot voice recognition | serial | quick-start PDF + code |
| [IR-Receiver](IR-Receiver/) | Hitec Remocon IR sensor, for the IR remote (**fitted on your robot**, as sold) | AD7 | `addon.json`, README (fitting, `REMOCON`, what it rules out), wiring drawing |
| [Wireless-Controller-2.4GHz](Wireless-Controller-2.4GHz/) | Hitec 2.4 GHz wireless gamepad #136080 | ERX/ETX via adapter board | Hitec manual + roboBASIC template |
| [Battery-LiFePO4](Battery-LiFePO4/) | Replacing the stock NiMH with a 2S LiFePO4 pack | Battery socket (adapter lead) | README: power budget, Wheelspin pack and charger picks, steps, **bench and battery harness** (XT30 leads, capacitor, watt meter, on-robot volt/amp meter, wiring diagrams), low-battery code change |
| [Controller-Upgrade-ESP32](Controller-Upgrade-ESP32/) | Replacing the MR-C3024 with an ESP32-S3 + 2× PCA9685 + BNO085 IMU on a printed carrier (**design draft**) | The MR-C3024's four standoffs | README (manual findings, parts, wiring, pin map), OpenSCAD carrier + STLs + renders, bench-test sketch |
| [Per-Limb-Current-Sensing](Per-Limb-Current-Sensing/) | Four INA226 sensors on the ESP32 upgrade: tells which arm or leg is straining or blocked (**design draft**) | I2C + the limbs' servo power | README (wiring, "power-split" leads, thresholds), strain-detection test sketch |
| [RoboNova-MkII-Bus-Servos](RoboNova-MkII-Bus-Servos/) | Rebuild on Feetech STS3215 smart bus servos: position, current and temperature feedback, teach-by-hand, collision stop (**concept + starter design**) | Replaces servos, brackets and controller | README (servo choice, IDs, electronics, sensing feet, other modern upgrades, roadmap), OpenSCAD brackets + sensing foot (STLs, renders), bus-servo and foot-pressure test sketches |
| [Spare-Bracket-Joints](Spare-Bracket-Joints/) | Seven extra joints built from a spare HR1B bracket set and more HSR-8498HB servos: head pan and tilt, hip yaw, waist yaw and pitch, wrist roll, upper-arm twist, ranked, with which fit one set (**design draft, not built**) | channels 10, 5 + 23, then 11 and 17 | README (the parts list, how the kit joins, a parts and channel budget, steps, checks), drawings of each |
| [Mechanical](Mechanical/) | Bracket kits, gear sets, printed parts | spare servo channels | README only |
| [SwivelHips](SwivelHips/) | Community printed hip-rotation kit | channels 5 + 23 | 11 STLs, README (designer's notes, parts, whether the extra joint helps), renders |
| [Voltage-Monitor](Voltage-Monitor/) | Two-resistor divider so the programs can read the battery voltage (the manual's last page). **Not fitted on your robot** | AD6 + a servo channel's V/G | README: parts, wiring, readings, calibration |
| [Voltmeter-Pod](Voltmeter-Pod/) | The LED voltmeter in its printed pod, on the LCD backpack (the lcd variant) | the battery leads | `addon.json` (the model: `../3D-Models/Voltmeter-Pod/`) |
| [As-Found-Electronics](As-Found-Electronics/) | **Split** (proposal 0094) into [LCD-Display](LCD-Display/), [Tilt-Sensor](Tilt-Sensor/), [LED-Pair](LED-Pair/), [Light-Sensor](Light-Sensor/) and [Sonar-MaxSonar-EZ1](Sonar-MaxSonar-EZ1/); kept (Decision 0038). The previous owner's 2009 fit: no voltage monitor on AD6 | AD ports, LCD | `addon.json` |

## How add-ons connect to the MR-C3024

Everything plugs into the controller on the robot's back (CD2 manual p.42 pinout):

| Connector | Used for |
|---|---|
| **AD0-AD7** (= I/O ports 32-39), top-right header bank | Analogue sensors, gyros, RC receivers |
| **ERX / ETX** UART | Bluetooth, HFS-R01 receiver (*not* the PC programming jack) |
| **LCD** terminal | Serial LCD module (`LCDINIT`, `LOCATE`, `PRINT`) |
| SCL / SDA (any two I/O pins) | I2C devices, bit-banged in roboBASIC (manual p.93 sample) |
| Servo ports 0-23 | 8 spare channels beyond the stock 16 (grippers, head, waist) |

Read analogue sensors with `a = AD(n)`. There are only 8 AD ports, and **each gyro uses two
of them**, so plan port use before you buy anything.

## Other useful finds

- **HMI Hitec Servo Programmer 1.02:** reprograms and tests HSR-8498HB servos. It was listed on
  robonova.de's support downloads, but the file itself wasn't archived.
- **Battery** (CD2 quick-start parts list): 1,000 mAh, 6.0 V, 5-cell NiMH. Hitec also approved
  a 7.4 V 2-cell LiPo *with a 6 V regulator*.

## Main sources

- CD2 `ROBONOVA-Manual-ENG.pdf` p.42-43 and p.90-93, `bluetooth.pdf`, `quickstart_ENG.pdf`
- [Hitec support knowledgebase (archived)](https://web.archive.org/web/2009/http://www.robonova.de/store/support/index.php)
- [Hitec RoboNova product page, 2007 (archived)](https://web.archive.org/web/2007/http://www.robonova.com/manager/product.php)
- [robonova.de accessories shop, 2012 (archived)](https://web.archive.org/web/2012/http://www.robonova.de/store/home.php?cat=7)
- [David Buckley's RoboNova pages](https://davidbuckley.net/DB/RoboNova/RoboNova.htm)
