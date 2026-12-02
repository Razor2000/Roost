# Adding servos to the RoboNova-1 (general guide)

The MR-C3024 drives **24 servos** and the stock robot uses **16**, so there are **8 spare
channels**. Every servo add-on (grippers, head pan/tilt, swivel hips, waist) uses these.

## Which channels are free

Servos are handled in four groups of six (`G6A`-`G6D`). Hitec's own template already marks the
unused ones. Its motor line (CD2 manual p.88) is:

```basic
GETMOTORSET G24,1,1,1,1,1,0, 1,1,1,0,0,0, 1,1,1,0,0,0, 1,1,1,1,1,0
'               0 1 2 3 4 5  6 7 8 9 ...                       23
```

| Group | Channels | Stock use | **Spare** | Natural use |
|---|---|---|---|---|
| G6A | 0-5 | left leg (ankle roll → hip roll) | **5** | swivel-hip / hip yaw |
| G6B | 6-11 | left arm (shoulder, upper arm, elbow) | **9, 10, 11** | gripper / wrist, head |
| G6C | 12-17 | right arm | **15, 16, 17** | gripper / wrist, head |
| G6D | 18-23 | right leg | **23** | swivel-hip / hip yaw |

"Left" and "right" follow the manual's servo-numbering pictures (p.10 and p.42); check yours
against the stickers. One forum user put the grippers on **9 and 15**, the next channel after
each elbow, which keeps arm code tidy.

## Making roboBASIC drive a new servo

1. Plug the servo in with the **grey/signal wire in the signal row**, the same way round as the
   others.
2. In your program (the template's header), change that channel's `0` to `1` in the
   `GETMOTORSET G24,...` line, then add a `DIR` value for it in its group's `DIR G6x,...` line.
3. Use `MOTOR G24` (already in the template) to switch all channels on.
4. Move it with the group's `MOVE G6B, …` line, adding the extra value for the new channel. You
   can also use `SERVO 9, 150`. The angle range is **10-190**, with **100 = centre**
   (1500 µs).
5. Calibrate it under **Compile → Set Zero Point**, like the other servos.
6. Update any of the template's motions where you want the new joint to move. Otherwise it just
   holds its position.

## HSR-8498HB cautions (David Buckley's bench tests)

- Measured travel was about 550-2430 µs end stop to end stop. roboBASIC's `SERVO` angle 10-190
  covers about 180°.
- **These digital servos are not happy with sparse or irregular pulses.** With fewer than about
  30 pulses they can overshoot and lock against an end stop, which can burn the H-bridge. A
  pulse under 440 µs switches the servo off until it's power-cycled. The MR-C3024 drives them
  correctly; this matters if you ever drive them from an Arduino or similar.
- Reading a servo's position (motion feedback) at the same moment as a PWM edge can freeze the
  servo and drive it into an end stop. Don't hammer position reads.
- Bench voltage: 6.41 V unloaded, 6.26 V with servos pulsing at 84 Hz.

## Power and weight

- The stock pack is 6 V, 1,000 mAh, and 16 servos already make it a roughly 60-minute robot.
  Each extra servo shortens run time. Add-on servos at the arms and head also raise the centre
  of gravity, so redo the zero points and test the tumbling moves carefully.
- Hitec's spec: HSR-8498HB runs at 6-7.4 V (7.4 kg·cm at 6 V, 9 kg·cm at 7.4 V). The MR-C3024
  accepts 6-8 V. If you fit **other** servos rated below 7.4 V while running a 7.4 V LiPo,
  protect them: forum users put a 1 A diode (1N4007) in the servo's + lead.

## Sources

- CD2 manual p.42 (servo groups) and p.88 (`GETMOTORSET` line)
- [David Buckley: Servo Notes](https://davidbuckley.net/DB/RoboNova/RoboNova_files/ServoNotes.txt)
- [Krause Robotik (Hitec dealer) spec page, 2009 (archived)](https://web.archive.org/web/2009/http://www.krause-robotik.de/robonova/robonova.htm)
- [Synthiam: Robonova Servo (pulse range)](https://synthiam.com/Community/Questions/Robonova-Servo-4535)
- [Robot MarketPlace RoboNova listing](http://robotcombat.com/products/0-HRC77003.html): "additional servos and brackets" for a turning head and waist
