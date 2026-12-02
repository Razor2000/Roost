# The mission: one set of software for every home robot, on film

**Goal:** software that can control all of these home robots with the same tools, shown on
film robot by robot: **get your robot working, use it for some basic things (then some advanced
ones), and hand it over to ROS 2**, in 18 stages every robot shares (`../Software/stages.json`).
New hardware isn't a stage: it makes a **variant**, the robot with some add-ons, which goes
through the stages again where they change it (proposal 0048). Along the way:
- **learn a robot:** find its servos and sensors with the probe page, and describe it once
  (a profile, a model, a `robot.json`);
- **simulate it:** its moves checked for balance and in physics, its mapping runs compared;
- **drive it and map with it:** the Control Room, on a PC or a phone;
- **hand it over to ROS 2** once its sensors are good enough.

**Three series, one set of tools:**

| Series | Robot | Shows |
|---|---|---|
| **1** | **The RoboNova-1** ([`../Humanoid/RoboNova1/Mission/`](../Humanoid/RoboNova1/Mission/README.md)) | Getting this kind of robot working first: a stripped-back stock humanoid built up to confident walking, mapping and ROS 2 |
| **2** | **Two robot arms**: the BCN3D Moveo ([`../Arm/Moveo/`](../Arm/Moveo/README.md)) and the Thor ([`../Arm/Thor/`](../Arm/Thor/README.md)) | The same tools on arms: probe, move library, reach and collision checks, "touch this point", mapping a workspace ([`Arms.md`](Arms.md)) |
| **3** | **Any robot, ending in a spider build** | A new robot learnt from scratch with the probe page, given a profile, simulated, filmed and mapped. The mapper already has an example spider ([`../Hexapod/Example-Spider/`](../Hexapod/Example-Spider/README.md)); its own folder, [`../Hexapod/Spider/`](../Hexapod/Spider/README.md), is made from the demo's guesses until it's built |

**Every step is filmed**, from a robot doing it badly to doing it well, so the videos show
what each change actually did.

| Read | For |
|---|---|
| [`Filming.md`](Filming.md) | The video series: what to film at each stage, the standard shots, the camera page |
| [`Courses.md`](Courses.md) | Easy, medium and hard courses for robots that move and for arms, and the walk styles and moods |
| [`Arms.md`](Arms.md) | Series 2: what the same software needs for arms |
| [`../Humanoid/RoboNova1/Mission/`](../Humanoid/RoboNova1/Mission/README.md) | Series 1: the RoboNova's stages, course, add-ons, mapping and calibration |
| [`../Development/Timeline/Timeline.md`](../Development/Timeline/Timeline.md) | What happened so far, robot and software side by side, and why |
