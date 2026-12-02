# The LED pair

The previous owner's homemade **infrared distance sensor**: one LED sends, a second part receives, and
the robot reads how much comes back on an analogue (AD) port with `AD(n)`. It was found on **AD1**.
It used to be part of the one bundle, *The LCD and sensors as found*
(`../As-Found-Electronics/`); proposal 0094 split it out, so it can be taken off, moved to another
port (its `pin` setting) or swapped for another distance sensor on its own.

- **Port:** one analogue port, default **AD1**; the pin setting takes any of AD0 to AD7, and the
  fit check catches two sensors on one port.
- **Weight and current:** 5 g and 9 mA, the bundle's guesses, **estimates until weighed and measured**.
- **In the simulator:** a short-range IR ray (`../../../../Software/sensors.json`, `led-pair`), its
  numbers (4 to 30 cm) **guessed from the Sharp GP2Y0A41's until it is measured**.
- **Not known yet:** which part is which, where it sits on the body, and its real range. Nothing here
  has been tested on the robot.

## Wiring

![The LED pair's three-wire lead on AD1](wiring.svg)

Signal, 5 V and ground to the AD port (colours a guess until the lead is looked at).
