# 0007. The Control Room is a browser app, not an Android app

**Date:** 2026-11-14 · **Status:** Accepted

## Context
Remote control and mapping need an app on a PC and a phone. The probe, camera and simulation
tools are web pages.

## Options
- An Android app (Kotlin + Chaquopy).
- **A browser app:** those pages joined into one, on a PC or a phone in Chrome or Edge.

## Decision
The browser app: the Robot Control Room (`Software/Control-Room/`, its name and folder in
Decision 0028). Chrome supports Web Serial over Bluetooth classic (SPP) on desktop (since 117)
and Android (2025), which is what the RoboNova's module uses; Android WebView doesn't, so an app
wrapping a web page would be worse. `rnmap` runs in the browser via Pyodide.

## Consequences
- One code base for PC and phone; nothing to install.
- No iPhone or Firefox robot link (no Web Serial): those need Wi-Fi (the ESP32 head, stage 12).
- Gamepad codes and telemetry notes are in `Software/Control-Room/README.md`.
