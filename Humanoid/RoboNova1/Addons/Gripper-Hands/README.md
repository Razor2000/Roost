# Gripper hands

## Hitec's official set

- Sold as the **"Hand Gripper Set"** by Hitec Europe (robonova.de, product 16257, a bestseller in
  2012), and secondhand as **"HITEC Robonova-1 Robot Gripper Hands with two HSR-8498HB Digital
  Servos"**.
- So: **one HSR-8498HB per hand**, replacing the fixed stock hand bracket (kit part
  HR1B-0011 "Hand Bracket") on the end of each forearm. The servo opens and closes the grip.
- **What I couldn't confirm:** how the jaw moves (a single moving "thumb" against fixed fingers
  is the usual design for one servo, but no archived photo or drawing shows it), the bracket part
  numbers, and the dimensions. Hitec's product page wasn't archived, and the dealer pages that
  survive don't describe it.

**Fitting** (from a Trossen Robotics forum thread):
- Plug the gripper servos into spare channels, suggested **9 and 15**.
- Set the starting position in roboBASIC, e.g. `SERVO 9, 150`.
- Third-party hand brackets were also sold separately.

See `..\Extra-Servos\` for enabling the channels in the template.

## Homemade alternative: "Hand of Bob" (2010)

- A hobbyist's pair of RoboNova hands cut from **brass sheet**, inspired by the
  "Melissa" hands.
- Driven by **2 × Futaba S3003** standard servos (one per hand), with cable ties as the
  "tendons".
- The builder said they came out **a bit large for the RoboNova** because of the servo size.
  A micro servo or the HSR-8498HB itself would keep the size down.
- The RobotShop page is behind a Cloudflare check, so the photos and video couldn't be collected
  here.

## Building your own (with the 3D printer)

- **Size:** match the stock hand. The forearm is about 21-25 mm wide, and the forearm plus hand
  is about 84 mm from elbow to fingertip (see `3D-Models\RoboNova-Block-Model\RoboNova.scad`).
- **Servo:** a second HSR-8498HB keeps everything on Hitec's protocol. A micro servo (for example
  an MG90S) is lighter. Either way, keep the extra weight low, because the arms swing hard in
  tumbling moves.
- **Simplest design:** one servo per hand, with its horn driving a thumb (or a jaw) against
  fixed fingers.

## Sources

- [robonova.de shop, Zubehör (archived, lists "Hand Gripper Set")](https://web.archive.org/web/2012/http://www.robonova.de/store/home.php?cat=7)
- [WorthPoint: RoboNova kit with gripper hands](https://www.worthpoint.com/worthopedia/hitec-robonova-robot-kit-1931535094)
- [Trossen Robotics: robonova-1 hand brackets](http://forums.trossenrobotics.com/showthread.php?3319-robonova-1-hand-brackets) (offline now)
- [Hand Of Bob - Alternative Robonova Robot Grippers](https://community.robotshop.com/robots/show/hand-of-bob-alternative-robonova-robot-grippers-new-video)
- CD2 `quickstart_ENG.pdf` parts list (HR1B-0011 Hand Bracket)

## Bauer Independents RN-1 grippers

Matt Bauer's company (Bauer Independents, the maker of MECH Puppeteer) also sold **RN-1
grippers**. The RoboControl PPC II Bluetooth template had example code for them on **servo ports
10 and 11**, not 9 and 15. Either works, as long as the channels are switched on in
`GETMOTORSET`. See `..\Bluetooth\README.md`.

## Found: Hitec's official manual, "Robonova Grip L/R" #138080

Hitec's manual: `../../Third-Party/Addons/Gripper-Hands/Hitec-Robonova-Grip-LR-138080.pdf`
(dated 10-07-07; the paper copy that came with the robot, photographed 2026-12-01, is beside it:
`Hitec-Robonova-Grip-LR-138080-paper.jpg`). It answers the thumb question:
- Each hand is a **black rubber grip shell that screws around a servo**. You take out the servo's
  case screws and reuse them to fix the grip on. The **servo horn drives the moving thumb/jaw**
  against fixed fingers.
- It needs a Hitec robot servo: HSR-8498HB (the RoboNova's own), HSR-5498SG, HSR-5980SG or
  HSR-5990TG.
- **Fitting:** plug into free servo ports, and check the controller's board markings for the
  numbers.
- **Testing:** use roboBASIC's *Servo Motor Real-time control* window (manual p.68), then add the
  positions to your `MOVE` lines. The manual's example motions are in the PDF.
- The photos show it fitted at the end of the forearm, below the elbow servo.
