# Head pan / tilt (moving head)

Hitec said the robot could be fitted with "additional servos and brackets" for a **turning
head and waist**, but no official head kit appears in the archives. Owners built their own
(RoboSavvy thread, 2007):

- **Pan only:** JavaRN fitted an **HSR-8498HB inside the chest cavity**, driving the head round.
- **Pan + tilt:** David McInnes and JavaRN fitted a **Lynxmotion pan/tilt kit**:
  - an **HS-422** servo in the chest, which had to be **trimmed** to fit, plus a custom bracket
  - a suggested alternative: keep a Hitec servo inside for pan, then a Hitec "U" bracket linking
    to an external HS-422 for tilt, with a camera glued to it
- **Power:** the HS-422 is a 6 V servo. They put a **1 A diode (1N4007) in its + lead**: anode
  toward the controller plug, cathode toward the servo. Never put it on the signal wire.
- **Serial jack clash:** the pan/tilt "fouls the interface cable socket", because the
  programming jack sits right behind the head. McInnes replaced the board's **2.5 mm 3-pole
  jack** with one on a flying lead.
- **Photo:** McInnes's install at http://www.btinternet.com/~superluminal/images/DSC01576.JPG
  (old site, probably offline).

**From a spare bracket set:** the head already sits on a servo horn screwed to the top body
frame, so a pan servo under it turns the stock head. Steps, parts and a drawing:
`..\Spare-Bracket-Joints\`.

**Channels:** use spare channels such as 10/11 or 17 (on this robot 16 is the dart trigger). See `..\Extra-Servos\`.

**Throne note:** a moving head changes the head-rest gap and the serial-cable route in
`3D-Models\Chair\Chair.scad`. Re-check `head_rest_gap` and the serial slot if you fit one.

## Sources

- [RoboSavvy: head pan/tilt thread](https://forum.robosavvy.com/viewtopic.php@f=4&t=1677.html)
- [Robot MarketPlace RoboNova listing](http://robotcombat.com/products/0-HRC77003.html)
