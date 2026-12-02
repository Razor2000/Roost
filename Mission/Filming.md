# Filming the series

The mission is told through video: the stock robot walking badly, through calibrated steps,
added sensors and confident turns, to a finished map and the handover to ROS 2. This page
says what to film, how to keep the shots comparable, and how the camera page helps.

Written 2026-11-14.

## The overview video (for the home page)

A trailer for the mission, with its own folder: `Overview-Video/` (kept on the PC, not published yet)
(scenes, the shots to film, the voice-over, and how to record it).

## The camera page

`../Software/Control-Room/Robot-Camera/camera.html` runs in Chrome on a PC or an Android phone:
- **records video** with a live overlay: robot name, stage, take, caption, time
- **finds the robot** from two coloured stickers on its head, and draws its path, heading and
  position in centimetres on the floor
- saves the track (CSV) and the position fixes (`L` lines the mapper reads) next to the video.

The tracked positions turn every filmed run into measurements: step length, turn angle,
drift over 1 m, the course time. See its README for setting up.

## The standard shots

Keep these the same for every episode, so runs can be compared side by side:

| Shot | How |
|---|---|
| **Overhead course shot** | Phone on a tripod or shelf, as high as possible, looking down at the whole arena. The same spot every time: mark the tripod's feet with tape. Mark the arena's 4 corners with tape for the page's floor calibration |
| **Side shot, tape measure** | At floor level, a tape measure along the walking line, for step length and how the feet land |
| **Close-up** | The part being fitted or the joint being tested (probe page snapshots work too) |

**The markers:** two round stickers about 2 cm across on top of the head, a bright one at the
front and a different bright colour at the back (for example green and magenta). Not
colours that are in the room or on the robot.

**Lighting:** even, from above; no sun patches moving across the floor.

## Episodes

| # | Episode | Stage | Film | Measure from the video |
|---|---|---|---|---|
| 0 | The simulation | — | Already made: `Media/Video/Simulation/` (`../Software/Simulation/player/`): the balance check move by move, and the virtual robot mapping arena E with the sonar and head variants | what to expect |
| 1 | Strip-down | A | Each add-on coming off, labelled | |
| 2 | The stock robot | A, 0 | Power-up, standing, the remote's moves | |
| 3 | Learning the robot | 0 | The probe page finding servos and limits, with live video | channel table |
| 4 | Calibration | 1 | The calibration routine, overhead + side | step length, turn angle, spread |
| 5 | Scripted course, stock | 2 | Course A and B from a script: expect drift | end-point error, time |
| 6 | Feeling its way | 3 | Touch-mapping a wall with the arms | |
| 7 | Building back up | 4 | Grips, the LCD in its case, sensors, Bluetooth: one short clip each | |
| 8 | Seeing ahead | 4 | Stopping before obstacles; getting up after a fall | stop distance |
| 9 | Power and turning | 5 | LiFePO4 + SwivelHips: the same course as episode 5 | turn error vs episode 5 |
| 10 | The first map | 6 | Arena E, overhead with the map building on the PC/phone screen beside it | map vs the real arena |
| 11 | The modern head | 7 | Arena E+, live map over Wi-Fi | return error |
| 12 | Handover to ROS 2 | 7-8 | The bridge, slam_toolbox and RViz running on the real robot | |

## Naming and storing

- **File names** (the page names them for you):
  `<robot>_stage<n>_take<n>_<date>-<time>.webm` (or `.mp4`), with matching `_track.csv`
  and `_fixes.log`.
- **Where:** `../Media/Video/<episode number>-<short name>/`. Big video files stay out of git
  (see `.gitignore`); upload finished episodes to a video site and link them from here.
- **Bandwidth:** videos are large. Copy them to the PC over USB or Wi-Fi, never over mobile
  data.

## Privacy

Film the arena, not the room: no faces, windows, documents or anything that shows where you
live. The overhead shot naturally keeps to the floor.
