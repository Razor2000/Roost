# 0027: A Bluetooth LE or Wi-Fi link in the Control Room

| | |
|---|---|
| **Status** | Accepted |
| **Opened** | 2026-11-19 (moved here from `NEXT-STEPS.md`, "Next: on the PC") |
| **Robots** | Any |
| **Where** | On the PC |
| **Area** | Drive and map (the link) (`../../Product/Features.md`) |
| **Issue** | (none yet) |

A planned piece of work, agreed by the maintainer when it was on the next-steps list. Tick each
step as it's done; when they all are, mark it **Done** (`README.md`, "How a proposal goes").

## The work

- [ ] **A Bluetooth LE or Wi-Fi link in the Control Room:** it reaches a robot only through Web
  Serial (Classic Bluetooth or USB), so boards with only Bluetooth LE (ESP32-S3, C3: the
  RoboNova's planned XIAO ESP32-S3) can't connect. **Web Bluetooth** with the Nordic UART Service
  (no network, Chrome on PC and Android, short range) or **Wi-Fi**, a WebSocket to the ESP32
  (longer range, any browser, but the robot needs a network, and an https page can't open a plain
  `ws://` connection, so it suits the copy served by `serve.py`). Either needs a link class in
  `js/link.js` beside `SerialLink` and `DemoLink`, a choice in the Connection tab, the Identify /
  Ping checks, and a test (`Car/Tamiya-Baja-King/Computer-Control.md`, "Why an original ESP32").

## Discussion

- 2026-11-19: moved from `NEXT-STEPS.md` as it was written there.
- 2026-11-19: [0041](0041-links-as-plug-ins.md) (Discussing) would make each link a file of its own; if it's accepted, this one's Web Bluetooth and WebSocket links are its first new transports.
