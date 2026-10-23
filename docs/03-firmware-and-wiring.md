# 3. Firmware and wiring

Hardware: Arduino Nano R4 (with headers), two hobby servos (pan + tilt), a
low-power laser module (under 5 mW), a separate 5V supply for the servos.

## Wiring

| Part | Connects to |
|---|---|
| Pan servo signal | D9 |
| Tilt servo signal | D10 |
| Laser module control | D7 (through a transistor, or a module with its own driver) |
| Servo power (+) | separate 5V supply, **not** the Nano's 5V pin |
| Servo supply ground | Nano GND (grounds must be shared) |

Two servos on USB power cause resets and jitter, so use the separate supply.

## Upload the firmware

1. Open `firmware/turret_firmware/turret_firmware.ino` in the Arduino IDE.
   The IDE needs the `.ino` inside a folder with the same name, which is why it's nested.
2. Tools → Board → **Arduino Nano R4**. Pick the port.
3. Upload.
4. **Close the Serial Monitor.** It blocks the port from Python.

## How it talks to Python

Python sends one line per frame over USB at 115200 baud:

```
pan,tilt,laser      e.g.  90,85,0
```

The firmware limits angles to pan 20-160 and tilt 50-130, starts with the laser
**off**, and turns the laser off if no command arrives for 0.5 s.

## Run with the Arduino

```
ls /dev/cu.usbmodem*
python turret_vision.py --port /dev/cu.usbmodemXXXX
```

Or in VS Code: **Turret: with Arduino** (it asks for the port).

- Turret moves the wrong way: add `--invert-pan` and/or `--invert-tilt`.
- Too twitchy / too slow: change `--gain` (default 0.03).
- The laser only turns on when: armed with `a`, locked on, countdown finished,
  and no person or hand detected.

Commit after each step works: `git add -A && git commit -m "Firmware flashed, servos responding"`
