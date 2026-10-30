# Laser Turret

A pan/tilt turret that finds a black balloon with a webcam and aims a low-power
laser at it, using an Arduino Nano R4. The laser never fires while any person,
or a hand on the balloon, is in view.

## Quick start

```
cd ~/Desktop/laser-turret
source .venv/bin/activate
python turret_vision.py --no-serial
```

In VS Code: **File → Open Folder → laser-turret**, then open the **Run and Debug**
panel and pick **Turret: dry run (no Arduino)**.

Keys (click the video window first): `m` mask, `a` arm/disarm laser, `q` quit.

## What you'll see

| On screen | Meaning |
|---|---|
| Yellow circle + red dot | Balloon found, tracking |
| Green circle + **3, 2, 1** (top right) | Locked on, nobody in view, counting down |
| **READY** / **FIRE** (top right) | Countdown done; FIRE only when armed with `a` |
| Orange circle, "HAND ON TARGET - BLOCKED" | A hand is on the balloon; tracking stops |
| Red box, "PERSON IN VIEW - LASER OFF" | A person (or part of one) is visible |

## Project layout

```
laser-turret/
├── turret_vision.py        run this
├── requirements.txt        Python packages (pip install -r requirements.txt)
├── vision/                 the camera code
│   ├── config.py           ALL tunable settings live here
│   ├── target.py           finding the black balloon (handles shine/glare)
│   ├── people.py           finding people, faces, hands
│   ├── tracker.py          aiming + 3-2-1 countdown + laser safety rules
│   ├── hud.py              drawing circles, boxes, countdown on screen
│   └── app.py              camera, keys, sending commands to the Arduino
├── firmware/
│   └── turret_firmware/
│       └── turret_firmware.ino   open this in the Arduino IDE
├── tools/
│   ├── download_balloons.py   get labeled black-balloon photos (Open Images)
│   └── capture_dataset.py     save training photos from your webcam
├── datasets/               training photos (not in git, created by the tools)
├── tests/
│   └── test_detection.py   checks that run without a camera
├── docs/                   the build guide, step by step
└── .vscode/                VS Code settings and run buttons
```

## Guide

1. [Setup: Homebrew, Python, environment](docs/01-setup.md)
2. [Phase 1: Camera and balloon detection](docs/02-phase1-camera-detection.md)
3. [Firmware and wiring](docs/03-firmware-and-wiring.md)
4. [Safety](docs/04-safety.md)
5. [Troubleshooting](docs/05-troubleshooting.md)
6. [Training a black-balloon model (YOLOv8)](docs/06-training-a-model.md)

## Keeping it organized

- New settings go in `vision/config.py`.
- New camera features get their own file in `vision/`.
- Each new phase of the build gets a numbered page in `docs/`.
- Run `python tests/test_detection.py` before committing; commit after each phase.
