# 2. Phase 1: Camera and balloon detection

Goal: the camera reliably finds the black balloon (in a dim room too), ignores
everything else, and knows when a person is in view or too close to the balloon.
No Arduino needed yet.

## Run it (dry run)

```
cd ~/Developer/laser-turret && source .venv/bin/activate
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
5. Put your hand on the balloon, or hold it by the knot. The circle turns
   **orange**, the screen shows **"HUMAN TOO CLOSE - LASER BLOCKED"**, the Terminal
   beeps, and the countdown stops. The thin orange ring is the keep-out zone.
6. Walk into the frame. A red box and **"PERSON IN VIEW - LASER OFF"** should
   appear. Faces (front or side) and upper bodies count, not just full bodies, so a
   partly visible person is caught too. The countdown resets. Stand right beside
   the balloon and it becomes "HUMAN TOO CLOSE".
7. Dim the lights. The balloon should stay circled, and the `scene` number at the
   bottom of the window drops. Below 50 the screen shows **"TOO DARK - LASER OFF"**.

## How detection works

Shiny black reflects the room, so on camera it often looks **gray**, not black.
A pixel counts as balloon if it is **truly dark** or a **colorless gray**. Walls,
curtains, wood and skin have some color, so they're left out. Shiny spots inside
the balloon are filled in, and the outline's overall shape is judged, so glare
and fingers at the edge don't break it. Dark things touching the frame edge (like
clothes) score lower.

**Dim light.** In a dim room the walls look gray too, so fixed brightness limits
stop working. Each frame the code measures how bright the room looks (`scene`,
0-255) and shrinks the limits to match: black has to be much darker *than the
walls*. In a brightly lit room nothing changes. If the room is so dark that people
can't be spotted reliably (`scene` under 50), the laser is blocked.

**Human too close.** The keep-out zone is the balloon plus a ring around it. Skin
color on the balloon or in the ring (a hand holding the knot), or a detected person
overlapping the zone, gives the warning. The ring check can't work in front of a
skin-colored background (beige wall, wood), so test in front of a white or gray one.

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
| Dim wall circled, or balloon lost in dim light | lower `GLOSS_REL` (try 0.75) |
| "HUMAN TOO CLOSE" with nobody near | something skin-colored (wood, cardboard) is beside the balloon: move it, or lower `KEEP_OUT_SCALE` (try 1.3) |
| Hand near the balloon not noticed | raise `KEEP_OUT_SCALE` (try 2.0) |
| Video laggy | raise `PERSON_EVERY_N` (try 6) |
| Countdown length | `COUNTDOWN_S` |

After changing settings, run the camera-free checks:

```
python tests/test_detection.py
```

## Done when

The balloon is tracked reliably as you move it, nothing else in the room is
circled, the countdown only runs when nobody is in view, holding the balloon gives
"HUMAN TOO CLOSE", and it still tracks with the lights dimmed.

Commit: `git add -A && git commit -m "Phase 1 complete"`
