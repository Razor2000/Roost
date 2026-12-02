# 0010. The overview video: real footage first, simulation from step 2; Piper voice, CC BY music

**Date:** 2026-11-14 · **Status:** Accepted

## Context
A trailer for the home page: "Can we take a 2009 RoboNova and get it to complete this
course?"

## Decision
- **Order:** the real course on film, then a simulated copy of it; no simulated robot until
  step 2, which opens with deliberately basic block models falling over.
- **Voice:** Piper (offline, open source) with `en_GB-northern_english_male` (CC BY-SA 4.0);
  `en_GB-alan` rejected (All Rights Reserved). Voice-over on the intro only, for now.
- **Music:** The Stanley Parable's music was the reference, but it's copyrighted;
  "Local Forecast – Elevator" by Kevin MacLeod (CC BY 4.0) gives the same calm, ironic feel.
- **Credits** roll at the end, naming the music and voice as their licences require.

## Consequences
- Big media stay out of git (`Media/Video/`), with tools to rebuild them.
- Licences are recorded in `THIRD-PARTY.md`.
