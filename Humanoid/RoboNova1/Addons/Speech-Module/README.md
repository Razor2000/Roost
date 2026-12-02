# Speech / sound module

From *ROBOT* magazine's article "Make Your Robonova-1 Speak!", kept on David Buckley's site.

- **Module:** Quadravox **QV306M1** sound chip. It plays WAV clips, holding up to about
  4 minutes in up to 240 clips, loaded from a PC with Quadravox's programmer/docking board.
  Supplier: Quadravox (tetraphon.com). It's discontinued now; a modern equivalent is a DFPlayer
  Mini or similar serial MP3 module.
- **Fits** in the chest cavity, on a small "buddy board" with a speaker.

## Wiring to the MR-C3024

- **Power:** from a **spare servo socket through its own voltage regulator**, plus a 100 µF
  capacitor. **Don't** power it from the comms or A/D sockets, because it can burn out the board's
  regulator.
  - Servo socket pins: ground on the outside edge, power in the middle, signal on the inside.
- **Data:** chip pin 1 to the robot's serial **ETX/ERX** port (the article names both). Tie
  BR0 and BR1 to ground for **2400 baud**.
- **Busy line:** to an A/D port (port 5 in the article), with a pull-down resistor.

## roboBASIC approach

1. Send the clip number over the serial port at 2400 baud.
2. Poll the busy line with `AD(5)`: **0 = playing, 255 = done**.
3. Wait about 10 ms before the next command.
4. Put the poll loop in a `GOSUB` routine to save program memory.

## Source

- [Make Your Robonova-1 Speak! (David Buckley's copy)](https://davidbuckley.net/DB/RoboNova/RoboNova_files/Make%20Your%20Robonova-1%20Speak!.htm):
  includes 8 figures, including the full circuit and the board fitted in the chest

## Alternative: Devantech SP03 speech synthesizer (`..\..\Third-Party\Addons\Speech-Module\SP03\`)

The SP03 speaks typed text (text-to-speech), so no recorded clips are needed. It connects over
I2C.
- `SP03.bas`: roboBASIC code for it.
- `SP03.jpg`: photo.
- The archive also has a firmware variant that adds a second I2C port for it (`05_c3024i2c`); that
  wasn't downloaded.

Source: [sc-robonova-archive](https://github.com/sherckuith/sc-robonova-archive) `20_sp03`. The SP03
is discontinued.
