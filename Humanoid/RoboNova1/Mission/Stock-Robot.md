# What the stock RoboNova-1 can do for the mission

"Stock" = the kit as sold: 16 HSR-8498HB servos, the MR-C3024 controller, the IR remote,
the 6 V NiMH pack and charger, programmed in roboBASIC. No sensors.

Numbers marked **model** come from the simulation (`../Simulation/`) and assume
the feet don't slip; **measure** them on your floor in stage 5 (Calibrate).

## Body

| | Value | Why it matters |
|---|---|---|
| Height | about 305 mm (Hitec: 12 in) | Sensor height if mounted on the head: about 300 mm |
| Width, arms hanging | about 170 mm over the shoulders (model) | Narrowest gap it fits through: allow 250 mm at first |
| Feet | 63 × 105 mm each, 131 mm across both (model) | Footprint for the course and the tip-over check |
| Weight | about 1.5 kg; weigh yours | Every add-on on the head raises the centre of mass |
| Servos | 16 × HSR-8498HB: 10 kg·cm, 0.20 s per 60°, 180° travel | Strong enough to walk and get up; weak arms for pushing |

## Moving

The moves in the move library (`../Simulation/moves/library/`) are the robot's
vocabulary: walks, turns, side-steps, get-ups, tumbles. Every one is checked for tipping over and run
in the physics on each variant (the Control Room's Move library shows which pass).

| Move | Distance per run (model) | Notes |
|---|---|---|
| `forward_walk` (two steps) | **about 10 cm forward**, ~2 cm sideways drift | About 2.6 s: roughly 4 cm/s |
| `fast_walk` | about 18 cm forward | Faster and less stable (the check flags it) |
| `backward_walk` | about 8 cm back | |
| `left_shift` / `right_shift` | about 8 cm sideways | |
| `left_turn` / `right_turn` | **can't be predicted** | No hip yaw: it turns by shuffling and letting the feet slip |

**Turning is the big limit.** The RoboNova has no joint that rotates a leg about its vertical
axis. Its turns twist the body over one foot and scuff the other round, so the angle depends
on the floor, the battery voltage and how worn the soles are. Expect several degrees of
error per turn. On a dead-reckoned course that error adds up, and it's the main reason the
stock robot can't map. The SwivelHips add-on (hip yaw on channels 5 and 23, in no variant now) fixes the cause;
a heading sensor measures the result.

## Sensing

| What | Stock? | Use for the mission |
|---|---|---|
| **Servo positions** (`MOTORIN`, `GETMOTORSET`) | **Yes** (the HSR-8498HB reports its position) | **Touch**: if a held joint is pushed away from its target, the robot has hit something. Also tells it its pose after a fall |
| IR remote | Yes | Driving it by hand (Get it working), start/stop commands |
| Distance, heading, tilt, sound, light | **No** (all add-ons) | Everything else |
| Battery voltage | **No**: the programs read `AD(6)`, but it needs a two-resistor divider ([Voltage-Monitor](../Addons/Voltage-Monitor/)), and this robot has none (AD6 is empty, checked 2026-11-24) | Stop before a brown-out ruins a run |

**Touch sensing with the stock robot (stage 11, Map, by touch):** hold the arms forward at shoulder height and
walk slowly. After each step, read the shoulder servos (`MOTORIN`). If one is pushed back by
more than a few units from where it was sent, something is in the way. Within dead-reckoning
error, that's a point on a wall or obstacle: a "touch map". It's slow and crude, but it's
real mapping with no add-ons at all. **Untested:** check how far a held HSR-8498HB can be
pushed before the reading changes, and whether reading positions disturbs the servos.

## Thinking and talking

| | Stock | Effect |
|---|---|---|
| Controller | MR-C3024, 7.37 MHz, roboBASIC | Fine for running moves and simple sensor rules |
| Arithmetic | Whole numbers only (`BYTE` 0-255, `INTEGER`) | No trigonometry: dead reckoning and maps belong on a PC (or an ESP32 later) |
| Program memory | Limited (roboBASIC shows the size when it compiles; the whole move library alone is about 5,000 lines) | Include only the library moves a program uses |
| Links | PC programming cable; **ERX/ETX serial** (free on a stock robot) | ERX/ETX is the way out: a Bluetooth module (on Current), or an ESP32 sending move commands (the ESP32 head) |

## What the stock robot can and can't do

| Task | Stock robot | Why |
|---|---|---|
| Walk a taped course by remote | **Yes** | Get it working |
| Run a known course from a script | **Yes, short ones** | Open-loop: heading error from turns adds up; keep it to a few turns, or square it up against walls |
| Detect a collision | **Probably** (servo positions) | Stage 11 (Map, by touch), to be tested |
| Avoid an obstacle it can't touch | **No** | Needs a distance sensor (Current has the chest sonar) |
| Map a space | **Only by touch**, roughly | No distance sensor, no heading, no maths on board |
| Get up after a fall | Yes, if it knows it fell | Needs a tilt sensor to know; the get-up moves are stock |

## Stage 5 (Calibrate): measure these on your floor

Write the results here. Use fresh batteries and the same floor every time.

| Measure | How | Result |
|---|---|---|
| `forward_walk` distance | 10 runs along a taped lane; mark the heel each time | |
| `forward_walk` drift | Sideways offset after 10 runs | |
| `backward_walk`, `left_shift`, `right_shift` | Same | |
| `left_turn`, `right_turn` angle | 10 runs on a taped cross; read the angle of the feet | |
| Angle spread | Biggest minus smallest of those 10 | |
| Time per move | Stopwatch over 10 runs | |
| Battery: runs until the voltage warning | Count full course runs per charge | |
| Push needed to move a held arm servo (touch test) | Push the hand with a kitchen scale | |
