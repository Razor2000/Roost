# Low sensors: seeing what the head looks over

**Status (2026-11-14): simulated only; nothing bought or fitted.** The low-sensors and
esp32-low fits (once the simulator's keys `6low` and `7low`, Decision 0018; no variant of the robot fits them yet).

The RoboNova's distance sensors sit 17-32 cm up (the chest sonar, the head IR, the ESP32 head).
With heights in the simulator (Decision 0017) they look straight over Course 1's low blocks
(the case 12 cm, the small box 10, the dumbbells 20) and it walks into them. A sensor low
down, looking ahead, sees them.

## The low-sensors variant: two short-range Sharp IRs

| Part | What | Why |
|---|---|---|
| 2 × **Sharp GP2Y0A41SK0F** | 4-30 cm, analog, 5 V, about 4 g each | Analog: the MR-C3024 reads it on an AD port with no new firmware (Decision 0004) |
| A small printed bracket | Holds both on the front, low down (about 6 cm up), angled 25° left and right | Two angled ones cover the robot's width; one straight ahead missed blocks off-centre |
| 2 × 3-wire leads | To two spare AD ports | `Mapping-Robot.bas` uses AD4 and AD5 (`LOW_PORT_L`, `LOW_PORT_R`): check they're free with the probe |

**Where:** the shins move as it walks, and the readings are taken standing still, so a bracket
on the front of each shin works; or one bracket on the hips' front plate with the sensors
angled down slightly. Either way, about 6 cm off the floor.

**Software:** `Mapping-Robot.bas` with `HAS_LOW = 1` sends `S2 GP2Y0A41` before its usual
`S` header, and two readings after each scan (`K -25 <raw>`, `K 25 <raw>`); the PC and the web
app convert them (`rnmap/protocol.py`, a typical fit: calibrate against a tape measure) and map
them as a second sensor with its own 4-30 cm range. What the low sensor finds, the head-height
sensor can't erase by looking over it.

## The esp32-low variant: a low 8-zone time-of-flight sensor

A VL53L5CX (the same as the esp32 variant's head), mounted low with its row of 8 zones looking ahead
across 45°. It talks I2C, so it rides with the ESP32 head (`../Controller-Upgrade-ESP32/`): the
ESP32 reads both, the head one and the low one. It's its own add-on, [`../Low-ToF/`](../Low-ToF/)
(2026-11-29; it was the ESP32 head's `low_tof` setting).

## What the simulator says (Course 1, 30 runs each)

**Not yet re-run.** The numbers were in a simulation by stage, `arena-a-robonova-low-sensors`, removed on
2026-11-27 (proposal 0079): simulations are now made by variant, and the RoboNova has no variant with the
low sensors yet. Once one exists, + New (Course 1, arena A) puts them in arena A's table
(`Software/Mapping/results/arenas/`). What the old table supported, until then:

- **Doing the job and getting home** (**Done**, Decision 0023). With a low sensor far more runs
  do the whole route and get home (both low variants; head and esp32 almost never do), and head-low
  far more often maps the course and really ends at the start (esp32-low against esp32: the ranges
  overlap). This is the clear gain.
- **Bumps.** **esp32-low** cuts them to about a quarter: a wide view low down is what a course like
  this needs. **head-low** bumps less while mapping, but its ranges overlap head's: two thin
  beams at each stop miss things it turns or side-steps into.
- **Reaching the end by waypoints** (End, not counting the way home): no clear difference
  between the four (the ranges overlap). An earlier 5-run table seemed to show one; it was chance.
- **Finding its own way to the finish** stays rare for all four.

All of it is simulated, with assumed step and turn errors: provisional until the robot is
calibrated.
