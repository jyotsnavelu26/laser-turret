# 2. Phase 1: Camera and balloon detection

Goal: the camera reliably finds the black balloon, ignores everything else, and
knows when a person is in view. No Arduino needed yet.

## Run it (dry run)

```
cd ~/Desktop/laser-turret && source .venv/bin/activate
python turret_vision.py --no-serial
```

USB webcam: add `--camera 1`. In VS Code use **Turret: dry run (no Arduino)**.

## Steps

1. If macOS asks for camera access, allow it for Terminal (or VS Code).
2. Hang the black balloon (or hold the black headphone case) in front of a light
   wall. A **yellow circle** with a **red dot** at its center should appear.
3. Move it to the white **+** in the middle of the frame. After a moment the circle
   turns **green** and **3, 2, 1** counts down in the top-right corner, then
   **READY** appears. In dry-run mode nothing moves, so you have to center it yourself.
4. Press `m` to open the mask window. White = what the code counts as the balloon.
5. Put your hand on the balloon. The circle turns **orange**, the screen shows
   "HAND ON TARGET - BLOCKED", and the countdown stops.
6. Walk into the frame. A red box and **"PERSON IN VIEW - LASER OFF"** should
   appear. Faces (front or side) and upper bodies count, not just full bodies, so a
   partly visible person is caught too. The countdown resets.

## How detection works

Shiny black reflects the room, so on camera it often looks **gray**, not black.
A pixel counts as balloon if it is **truly dark** or a **colorless gray**. Walls,
curtains, wood and skin have some color, so they're left out. Shiny spots inside
the balloon are filled in, and the outline's overall shape is judged, so glare
and fingers at the edge don't break it. Dark things touching the frame edge (like
clothes) score lower.

## Tuning

All settings are in `vision/config.py`. The defaults should work; change one at a
time if needed.

| Problem | Change |
|---|---|
| Beige wall or curtains picked up | lower `NEUTRAL_S_MAX` (try 20) |
| Shiny balloon missed | raise `NEUTRAL_S_MAX` (try 40) |
| Too much dark background picked up | lower `DARK_V_MAX` (try 40), or use the slider |
| Matte black balloon missed | raise `DARK_V_MAX` (try 80), or use the slider |
| Balloon merges with your gray shirt | raise `SPLIT_PX` (try 20) |
| Odd-shaped balloon missed | lower `MIN_CIRCULARITY` (try 0.6) |
| Small specks picked up | raise `MIN_AREA` |
| Video laggy | raise `PERSON_EVERY_N` (try 6) |
| Countdown length | `COUNTDOWN_S` |

After changing settings, run the camera-free checks:

```
python tests/test_detection.py
```

## Done when

The balloon is tracked reliably as you move it, nothing else in the room is
circled, the countdown only runs when nobody is in view, and a hand on the
balloon blocks it.

Commit: `git add -A && git commit -m "Phase 1 complete"`
