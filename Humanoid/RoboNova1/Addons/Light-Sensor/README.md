# Light sensor

This is the add-on `light-sensor` (`addon.json`): split out of the as-found bundle
(`../As-Found-Electronics/`) by proposal 0094. The previous owner's had it on **AD2**; the `pin`
setting takes any of AD0 to AD7. It gives the new word `light`, is **not simulated** (the simulator
has no light), and weighs 5 g and 9 mA, the bundle's guesses until weighed and measured.

![The light sensor's three-wire lead on AD2](wiring.svg)

Signal, 5 V and ground to the AD port (colours a guess).

Sold by Hitec Europe as a Robonova accessory and listed as a robonova.de bestseller
(product 16220). It's a single analogue output read with `AD(n)`, just like the other AD-port
sensors.

The product page itself wasn't archived, so there are no specs or photos. Any 5 V analogue
light sensor (an LDR in a voltage divider, or a phototransistor module) wired Signal / 5V / GND
to a free AD port does the same job.

## Sources

- [robonova.de accessories shop, 2012 (archived)](https://web.archive.org/web/2012/http://www.robonova.de/store/home.php?cat=7)
