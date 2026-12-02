# Add-ons

Real parts this robot can be fitted with, one folder each with its `addon.json` (the format: [`Software/addons.py`](../../../Software/addons.py)). A variant (`../variants.json`) is the robot with some of them, each set up by its settings.

| Folder | Add-on | Part |
|---|---|---|
| [Gripper-Switch](Gripper-Switch/) | A microswitch on the gripper | Omron SS-5GL lever microswitch |
| [Wrist-IMU](Wrist-IMU/) | An IMU on the wrist | Bosch BNO055 breakout |
| [Wrist-IR](Wrist-IR/) | An IR distance sensor on the wrist | Sharp GP2Y0A21YK0F |
| [Overhead-Camera](Overhead-Camera/) | A camera over the workspace | Raspberry Pi Camera Module 3 on a Pi, above the table |
| [Closed-Loop-Steppers](Closed-Loop-Steppers/) | Closed-loop steppers | NEMA 17 closed-loop steppers with encoders (e.g. StepperOnline 17HS19 + CL57T) |
| [Power-Monitor](Power-Monitor/) | A voltage and current monitor on the stepper supply | INA226 breakout on the 12 V or 24 V supply |
| [Onboard-Board](Onboard-Board/) | A board on the arm for its sensors | ESP32-S3 DevKit, or a Raspberry Pi 4 |
