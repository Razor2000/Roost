# Compass (Devantech CMPS03)

`../../Third-Party/Addons/Compass-CMPS03/compass.bas` is a roboBASIC I2C routine for the Devantech **CMPS03** compass module, so the robot
can tell which way it's facing. It's bit-banged over two I/O pins, as in the manual's p.93 I2C
sample.

i-Bot's custom firmware adds a second hardware I2C port, but this file doesn't need it. The
CMPS03 is discontinued; its successors are the CMPS10 and CMPS14. Check the I2C address and
register map if you use a newer module.

Source: [sc-robonova-archive](https://github.com/sherckuith/sc-robonova-archive) `18_compass`
(untested by the archive author). The I2C wiring diagram is `..\..\Third-Party\Docs\Images\i2c_connection.GIF`.

## Wiring the CMPS14 (here since 2026-11-27, not fitted yet)

A drawing of the lead (not to scale, not built yet). It follows the 2007 I2C drawing that came
with `compass.bas` (`../../Third-Party/Docs/Images/i2c_connection.GIF`), the CMPS14 datasheet's
pin list and the header labels on the manual's p.42 board drawing. The wire colours are only
suggestions.

![A CMPS14 wired to PWM0 and PWM1 on the MR-C3024's top-left header](wiring.svg)

- **The CMPS14's six pins** (from its datasheet): 3.3-5V, SDA/TX, SCL/RX, Mode, Factory use,
  0V. Leave **Mode empty for I2C** (pulling it to 0 V selects serial; it's read only at power-up)
  and leave Factory empty.
- **On the controller,** the top-left header has eight columns, read from the left (seen from
  behind the robot): SCL, SDA, PWM2, PWM1, PWM0, LCD, ERX, ETX. The 2007 drawing crosses out the
  SCL/SDA columns and puts **SDA on PWM0's signal pin and SCL on PWM1's**. `compass.bas` drives
  ports **46 (SDA) and 47 (SCL)**, so PWM0 is probably port 46 and PWM1 port 47. That pairing
  is worked out, not checked: if the bench test reads nothing, swap the two signal wires.
- **Power** from the same header: 5 V from a middle-row pin and 0 V from an edge-row pin, as the
  2007 drawing shows. **Measure it first** (robot on, nothing plugged in): middle row to edge row
  should read about 5 V. The CMPS14 takes 3.3-5 V and about 18 mA. Never the battery voltage.
- **Two 4.7 kΩ pull-ups,** SDA to 5 V and SCL to 5 V, as the 2007 drawing has. The datasheet
  pages read don't mention pull-ups on the module, and the hand-driven I2C needs them to bring
  the lines high. Splice them into the lead and cover the joints with heat-shrink.
- **Keep the lead short** (the hand-driven I2C is slow but has no error checks), and route it
  clear of the servos: where the compass sits is proposal 0058: a printed bridge behind the head
  (`../../3D-Models/Compass-Mount/`).
- The ERX/ETX pins stay as they are (the Bluetooth lead's).

To build and test it on the bench:
1. **Four female-to-female jumper wires**, about 15-20 cm (head height to the controller): red,
   black, blue, yellow.
2. **Pull-ups:** solder one 4.7 kΩ resistor between the red and blue wires and one between the
   red and yellow, near the controller end. Heat-shrink over each joint.
3. **Battery unplugged:** red on PWM0's middle pin, black on PWM1's edge pin, blue on PWM0's
   signal pin, yellow on PWM1's signal pin. The other ends: red to 3.3-5V, blue to SDA/TX,
   yellow to SCL/RX, black to 0V.
4. **Meter, robot on, compass unplugged at its end:** red to black about 5 V. Then plug it in.
5. **Bench test:** load `compass.bas` (the LCD shows the bearing every second). Turn the robot
   slowly by hand through a full circle: the bearing should climb through 0-359. If it reads 0
   or 255 all the time, swap blue and yellow at the header and try again.
6. **Then the servos:** switch them on and holding and check the bearing doesn't jump
   (caveat 3 below).

## A compass to buy today: the CMPS14 (looked into 2026-11-15)

**Verdict: a good compass for a turning-head variant (gyros-head), and the easiest to fit to the stock MR-C3024.**
Two caveats: it's a magnetic compass, so the servo motors can upset it, and the I2C link from
roboBASIC is untested. If the ESP32 head (a variant of its own) is coming soon, skip it: the BNO085 planned
there is cheaper and better indoors (`../Controller-Upgrade-ESP32/`). Not bought or tried: this
is from the maker's datasheet.

**Why it suits the RoboNova**
- **It looks like a CMPS03 to the robot:** the same I2C address (0xC0) and registers: the bearing
  in tenths of a degree (0-3599) in registers 2-3, as one byte (0-255) in register 1. So
  `../../Third-Party/Addons/Compass-CMPS03/compass.bas` should read it unchanged.
- **3.3-5 V, about 18 mA, 5 V signals:** nothing extra for the MR-C3024.
- **Better than the CMPS03:** a BNO080 fuses its magnetometer, gyro and accelerometer, so the
  bearing is tilt-compensated (it stays right while the robot leans as it walks) and smoother.
  It also gives pitch and roll (registers 4-5; ±180° roll in 0x1C-0x1D), so it could replace
  the tilt sensor.
- **Calibrated at the factory;** background calibration can be switched on, and a calibration
  stored on the module (command sequences in the datasheet).
- **Accuracy:** no figure for the module; the BNO080 chip is quoted at about 2° still and 3.5°
  moving. That's in line with what the simulator assumes for a turning-head variant (gyros-head) (`rnmap/sim.py`
  `HEADING["compass"]`: ±3° noise and up to 4° of local bias).
- **Price:** about $41 (RobotShop US), €48 (EU); the UK price wasn't checked.

**The caveats**
1. **Use I2C, not its serial mode** (9,600 baud, TTL): the MR-C3024's one spare serial port
   (ERX/ETX) is the Bluetooth link's.
2. **The I2C link is the risk.** `../../Third-Party/Addons/Compass-CMPS03/compass.bas` drives the two pins by hand, slowly, and ignores
   the acknowledge bits; it was written for the CMPS03 and isn't known to have been run on a
   robot. **Try it on the bench first:** read the bearing to the LCD and turn the robot by hand.
3. **Magnetism.** The bearing always comes from the magnetometer (there's no gyro-only heading
   register), and every servo has a motor magnet. Mount it as far from the servos as you can, on
   a short plastic mast, not right above the head pan servo. Calibrate it on the robot, then
   check the bearing doesn't jump when the servos power up. Give it a clean 5 V supply: the
   datasheet warns that a noisy one upsets it.
4. **`Mapping-Robot.bas` doesn't read a compass yet.** The PC side already takes a heading
   (`H <degrees>`, `../../../../Software/Mapping/rnmap/protocol.py`); the robot program needs the I2C
   routine and an `H` line after each move.

**The alternatives**

| Option | Heading indoors | With the MR-C3024 | Verdict |
|---|---|---|---|
| **CMPS14** | Magnetic, fused with the gyro, tilt-compensated | Yes, as a CMPS03 | **Best for a turning-head variant (gyros-head)** |
| **BNO085 breakout** (Adafruit #4754, about £20-25) | Can use the gyro alone (game rotation vector), so the servos' magnets don't upset it; drifts slowly | No: its protocol is too much for roboBASIC | **Best overall**, with the ESP32 head (its own variant) |
| **BNO055 breakout** | A gyro-based heading mode, by simple register reads | Maybe: the BNO055 is known for I2C timing trouble, which hand-driven pins may not cope with | Riskier than the CMPS14 |
| **A bare magnetometer** (QMC5883L, HMC5883L, LIS3MDL) | Raw readings only | No: tilt correction and trigonometry, which roboBASIC can't do (whole numbers, no atan) | Avoid |
| **CMPS12** | The CMPS14's BNO055-based predecessor | Like the CMPS14 | The CMPS14 replaces it |

Sources: the [CMPS14 datasheet](https://www.robot-electronics.co.uk/files/cmps14.pdf) (Devantech),
[RobotShop](https://www.robotshop.com/products/tilt-compensated-magnetic-compass-cmps14) and
[RobotGear](https://robotgear.com.au/Product.aspx/Details/6782-Devantech-CMPS14-Tilt-Compensated-Compass-Module)
listings, [BNO080 module figures](https://thinkrobotics.com/products/bno080-high-precision-9-axis-ahrs-sensor-module).
