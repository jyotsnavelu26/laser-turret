# 3. Firmware and wiring

Hardware: Arduino Nano 33 BLE Sense Rev2, two 180° MG90S servos (pan + tilt), a
250 mW 650 nm laser (12 × 45 mm) switched by an Adafruit MOSFET driver, and a 5 V 4 A wall supply
for the servos and laser. Parts, wiring picture and assembly: [Hardware build](07-hardware-build.md).

## Wiring

![Breadboard wiring](images/breadboard-wiring.svg)

| Part | Connects to |
|---|---|
| Pan servo signal (orange) | D9 |
| Tilt servo signal (orange) | D10 |
| Servo power (red) / ground (brown) | top +5 V / GND rails (wall supply), **never** the Nano |
| Laser switch board In (white) | D7, plus a 10 kΩ resistor from D7 to GND |
| Laser switch board V+ (red) | +3.3 V laser rail (3.3 V converter → key switch) |
| Laser, buzzer | switch board + and − terminals |
| Nano GND | GND rail (all grounds are joined) |
| Nano USB | laptop |

## Upload the firmware

1. Arduino IDE: Tools → Board → Boards Manager → install **Arduino Mbed OS Nano Boards**.
2. Open `firmware/turret_firmware/turret_firmware.ino`. Tools → Board → **Arduino Nano 33 BLE**. Pick the port.
3. Upload. On power-up both servos go to 90 (straight ahead, level).

## Check the directions (once, laser key OFF)

Serial Monitor at 115200 baud, line ending **Newline**:

| Type | Should happen | If not |
|---|---|---|
| `120,90,0` | head turns LEFT | set `PAN_REVERSED = true` |
| `90,120,0` | head looks UP | set `TILT_REVERSED = true` |
| `90,90,0` | straight ahead and level | set `PAN_TRIM` / `TILT_TRIM` (degrees) |
| `0,90,0`, `180,90,0`, `90,0,0`, `90,180,0` | full right, full left, straight down, straight up | servo buzzes at an end: move `SERVO_MIN_US` up / `SERVO_MAX_US` down by 50 |

Upload again if you changed anything, then **close the Serial Monitor** (it blocks the port from Python).

## How it talks to Python

One line per frame over USB at 115200 baud:

```
pan,tilt,laser      e.g.  95,110,0
```

| Number | Pan | Tilt |
|---|---|---|
| 0 | full right | straight down |
| 90 | straight ahead | level |
| 180 | full left | straight up |

The firmware sends the servos 500-2400 µs pulses (their full 180°), starts with the laser
**off**, turns it off if no command arrives for 0.5 s, blocks it when tilted more than
20° down (it would hit the turret's base or the table), and cuts it after 10 s on (then 5 s rest).
Short breaks don't restart the 10 s; only 5 s with the laser off does.

## Run with the Arduino

```
python turret_vision.py --list-cameras        # which number is the webcam?
ls /dev/cu.usbmodem*
python turret_vision.py --port /dev/cu.usbmodemXXXX
```

- Chases away from the balloon: fix the direction in the firmware first (table above).
  `--invert-pan` / `--invert-tilt` also flip it, in the app only.
- Too twitchy / too slow: change `--gain` (default 0.03).
- The laser only turns on when: armed with `a`, locked on, countdown finished, no person
  in view, nobody too close to the balloon, the room isn't too dark, and the head isn't
  aimed more than 20° down.
