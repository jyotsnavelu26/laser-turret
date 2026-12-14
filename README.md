# Laser Turret

A pan/tilt turret that finds a black balloon with a webcam and aims a laser at
it, using an Arduino Nano 33 BLE Sense Rev2 and two 180° servos. The webcam rides on the
turret, so it turns 180° left-right and 180° up-down with the laser. It keeps working in a dim room, warns
**HUMAN TOO CLOSE** when someone is holding or standing next to the balloon, and
blocks the laser whenever it detects a person.

![The assembled webcam turret](cad/webcam_turret/renders/assembly.png)

> [!WARNING]
> The laser is **250 mW, 650 nm: Class 3B**. A direct hit or a mirror-like reflection can
> damage an eye faster than you can blink. Everyone in the room wears **OD4+ 650 nm goggles**
> whenever the laser has power, the key switch stays **off** except when firing, and nobody
> holds the balloon. Person detection is a backup, not a guarantee.
> Read [Safety](docs/04-safety.md) before building or running this.

## Get the code

```
git clone https://github.com/jyotsnavelu26/laser-turret.git ~/Developer/laser-turret
cd ~/Developer/laser-turret
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Full setup (Homebrew, camera permission, VS Code): [docs/01-setup.md](docs/01-setup.md).

## Quick start

```
cd ~/Developer/laser-turret
source .venv/bin/activate
python turret_vision.py --no-serial
```

In VS Code: **File → Open Folder → laser-turret**, then open the **Run and Debug**
panel and pick **Turret: dry run (no Arduino)**.

Keys (click the video window first): `m` mask, `a` arm/disarm laser, `s` searching on/off, `q` quit.

Which camera number is the webcam? `python turret_vision.py --list-cameras`

## What you'll see

| On screen | Meaning |
|---|---|
| Yellow circle + red dot | Balloon found, tracking |
| Green circle + **3, 2, 1** (top right) | Locked on, nobody in view, counting down |
| **READY** / **FIRE** (top right) | Countdown done; FIRE only when armed with `a` |
| Orange circle, "HUMAN TOO CLOSE - LASER BLOCKED" | A hand is on or right next to the balloon (holding it), or a person is beside it. Terminal beeps; aiming pauses while a hand is there |
| Red box, "PERSON IN VIEW - LASER OFF" | A person (or part of one) is visible |
| "TOO DARK - LASER OFF" | Too little light to spot people reliably; add light |
| "AIMED TOO LOW - LASER OFF" | The head points more than 20° down (it would hit the base or the table) |
| Bottom line: `scene 190  dark <= 60 ...` | Room brightness and the limits in use (they shrink in a dim room) |

## Parts

Everything to buy, print and already have is in **[PARTS.md](PARTS.md)** (about $54 plus
shipping for the final build). The 3D-printable files (STL for printing, STEP for Fusion 360 /
SolidWorks) are in [`cad/webcam_turret/`](cad/webcam_turret/).

## Project layout

```
laser-turret/
├── turret_vision.py        run this
├── requirements.txt        Python packages (pip install -r requirements.txt)
├── PARTS.md                parts list: buy, print, already have
├── vision/                 the camera code
│   ├── config.py           ALL tunable settings live here
│   ├── target.py           finding the black balloon (handles shine/glare)
│   ├── lighting.py         measuring room brightness, adjusting for dim light
│   ├── people.py           finding people, faces, hands; the keep-out zone
│   ├── tracker.py          aiming + 3-2-1 countdown + laser safety rules
│   ├── hud.py              drawing circles, boxes, countdown on screen
│   └── app.py              camera, keys, sending commands to the Arduino
├── firmware/
│   └── turret_firmware/
│       └── turret_firmware.ino   open this in the Arduino IDE
├── cad/                    3D models (see cad/README.md)
│   ├── webcam_turret/      THE FINAL BUILD: STL, STEP, drawings, renders, print notes
│   ├── servo/              earlier servo version (not used)
│   └── (top level)         stepper version (not used)
├── tools/
│   ├── make_synthetic_balloons.py   draw labeled black-balloon training images
│   └── capture_dataset.py           save training photos from your webcam
├── datasets/               training images (not in git, created by the tools)
├── tests/
│   └── test_detection.py   checks that run without a camera
├── docs/                   the build guide, step by step
│   └── images/             wiring and power diagrams
└── .vscode/                VS Code settings and run buttons
```

## Guide

1. [Setup: Homebrew, Python, environment](docs/01-setup.md)
2. [Phase 1: Camera and balloon detection](docs/02-phase1-camera-detection.md)
3. [Firmware and wiring](docs/03-firmware-and-wiring.md)
4. [Safety](docs/04-safety.md)
5. [Troubleshooting](docs/05-troubleshooting.md)
6. [Training a black-balloon model (YOLOv8)](docs/06-training-a-model.md)
7. [Hardware build: parts, wiring, 3D prints, assembly](docs/07-hardware-build.md) (the final build)
8. [Stepper turret](docs/08-stepper-turret.md) (older design, not used)
9. [Power map](docs/09-power.md) (older design, not used)

## Dataset and trained model

The black-balloon training images are **not stored in git** (about 100 MB). They are
drawn by a script, so you can make the 2,000 training + 300 validation images again
any time:

```
python tools/make_synthetic_balloons.py
```

They go to `datasets/synthetic_black_balloons/`, ready for YOLOv8. A sample:

![Sample of the synthetic dataset](docs/images/synthetic-dataset-preview.jpg)

There is no trained model yet. Training (YOLOv8) is the next step in
[docs/06-training-a-model.md](docs/06-training-a-model.md); model files (`*.pt`, `runs/`)
are kept out of git too.

## Keeping it organized

- New settings go in `vision/config.py`.
- New camera features get their own file in `vision/`.
- Each new phase of the build gets a numbered page in `docs/`.
- Run `python tests/test_detection.py` before committing; commit after each phase.
