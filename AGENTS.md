# Project notes

Pan/tilt turret (Arduino Nano 33 BLE Sense Rev2, two 180° servos, webcam on the head).
It finds a black balloon, tracks it in dim light, shows HUMAN TOO CLOSE when someone is
near the balloon, and keeps the laser (250 mW, Class 3B) off whenever it sees a person.

## Layout
- `turret_vision.py` - run this (`--no-serial` = dry run, no Arduino)
- `vision/config.py` - every tunable setting
- `vision/target.py` balloon detection, `lighting.py` dim light, `people.py` people and hands
- `vision/tracker.py` - aiming, 3-2-1 countdown, laser rules
- `vision/hud.py` overlay, `vision/app.py` camera / keys / serial
- `firmware/turret_firmware/turret_firmware.ino` - Arduino code
- `tools/` dataset scripts, `datasets/` images (not in git)
- `tests/test_detection.py` - tests that don't need a camera
- `docs/` - build guide, one numbered page per phase

## Commands
```
python3.11 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
python tests/test_detection.py        # must say ALL PASSED before committing
python turret_vision.py --no-serial   # dry run
```
If `.venv` isn't active, use `.venv/bin/python` instead of `python`.

## Rules
- Settings go in `vision/config.py`, not hard-coded.
- Work on a branch, never straight on `main`.
- Run the tests before every commit. Behaviour change = new check in `tests/test_detection.py`.
- Small commits, messages like `vision: handle glare on gray walls`.

## Safety rules
Both of us have to approve any change to these:
- Don't lower `TOO_DARK_V`. `COUNTDOWN_S` stays at 3 s or more.
- Laser starts disarmed. `q` always turns it off.
- No firing while a person is in view, a hand is too close, it's too dark, it's searching,
  or it's aimed below `FIRE_TILT_MIN`.
- Firmware: laser off after 0.5 s with no serial, when aimed more than 20° down, and after 10 s of firing.
- Files involved: `vision/tracker.py`, `vision/app.py`, `vision/people.py`,
  `vision/lighting.py`, `vision/config.py`, `firmware/`.
- Person detection is a backup, not a guarantee. See `docs/04-safety.md`.

## Where we left off
<!-- update at the end of every session -->
- Phase: hardware build (`docs/07-hardware-build.md`)
- Next:
- Open questions:
