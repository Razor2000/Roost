# Robonova Bluetooth Controller #136067

The black folding gamepad Hitec/Multiplex sold for the RoboNova (manual dated 22-01-2007). It
pairs with the **Robonova Bluetooth Module** fitted in the robot (see `..\README.md`) and sends
**one byte per key press** over the Bluetooth serial link.

## Power: not rechargeable

- **1 × AAA 1.5 V battery**, under the battery cover (14) on the back.
- About **39 hours** standby connected, or **3.5 hours** of continuous use.
- There's a power switch (12) on the side and a two-colour LED (3).
- The **GamePad Lock** (10) holds the folding halves closed.
- If it's been stored with a battery inside, check the contacts for corrosion first.

## Key codes (as sent to the robot)

| Key | Value | | Key | Value |
|---|---|---|---|---|
| Up | 69 | | A | 73 |
| Down | 66 | | B | 74 |
| Left | 68 | | C | 72 |
| Right | 67 | | D | 65 |
| L | 71 | | R | 70 |
| Start | 75 | | | |

## roboBASIC (from the manual)

```basic
DIM A AS BYTE
Retry:
ERX 4800, A, Retry          ' receive a key from the Bluetooth module
IF A = 71 THEN GOSUB WALK   ' L key pressed -> walk
' ... one IF per key ...
```

The link runs at **4800 baud**, the Bluetooth module's factory speed.

**Note on `..\..\..\Third-Party\Addons\Bluetooth\bluetooth.bas`:** it was written for PC keyboard letters, so with this pad its
`A`-`E` codes (65-69) land on **D, Down, Right, Left, Up**. To use every key, extend its
`IF RxIn=…` list with this table (70-75 for R, L, C, A, B, Start).

## In your robot's program

`..\..\..\Programs\current\Owner-Safe-Start.bas` reads this pad between moves, alongside the IR remote:
D-pad walks and steps, L/R turn, A fires the dart (bows with no launcher), B loads it (sits with
no launcher), C toggles sonar walking, D switches the dart launcher setting (fitted / not fitted), Start
sits and switches the servos off. The full table is in
`Software\roboBasic\README.md`.

## Specs

- Folded: 145 × 44 × 30.5 mm. Open: 145 × 127 × 30.5 mm. Weight 130 g with the battery.
- Current: 1-10 mA in standby, 2-50 mA in use.

Source: Hitec/Multiplex manual `../../../Third-Party/Addons/Bluetooth/Controller-136067/Robonova-Bluetooth-Controller-136067.pdf`, from
http://www.krause-robotik.de/service/download/doku/bt_controller.pdf
