"""
Quick checks that run without a camera, using made-up test images.

Run from the project folder:
    python tests/test_detection.py
"""

import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from vision import hud  # noqa: E402
from vision.tracker import Tracker  # noqa: E402

BEIGE = (150, 175, 205)
rng = np.random.default_rng(0)


def wall(bgr):
    f = np.zeros((480, 640, 3), np.uint8)
    f[:] = bgr
    return np.clip(f + rng.normal(0, 4, f.shape), 0, 255).astype(np.uint8)


def balloon(f, c=(380, 220), ax=(85, 105), gray=False, glare=True):
    base = 140 if gray else 35
    if gray:   # glossy black under bright light: mostly gray, darker shadow rim
        cv2.ellipse(f, c, ax, 0, 0, 360, (85, 85, 88), -1)
        cv2.ellipse(f, (c[0] - 6, c[1] - 8), (ax[0] - 14, ax[1] - 16), 0, 0, 360,
                    (base, base, base + 5), -1)
    else:
        cv2.ellipse(f, c, ax, 0, 0, 360, (base, base, base + 5), -1)
    if glare:   # shiny streak, partly at the edge
        cv2.ellipse(f, (c[0] + 40, c[1] - 50), (35, 18), -30, 0, 360, (235, 235, 235), -1)
        cv2.circle(f, (c[0] - 30, c[1] - 20), 12, (250, 250, 250), -1)
    cv2.line(f, (c[0], c[1] + ax[1]), (c[0], 479), (40, 40, 40), 2)   # string
    return f


def fingers(f, x=330, y=260):
    for i in range(4):
        cv2.rectangle(f, (x + i * 28, y), (x + 22 + i * 28, y + 100), (120, 160, 215), -1)
    return f


def run(frame, steps=3):
    t = Tracker()
    for i in range(steps):
        r = t.step(frame.copy(), now=i * 0.1)
    return r


failures = []


def check(name, cond):
    print(("PASS  " if cond else "FAIL  ") + name)
    if not cond:
        failures.append(name)


# ---- detection ----
f = balloon(wall(BEIGE))
cv2.rectangle(f, (0, 400), (170, 479), (30, 25, 20), -1)   # dark clothes at edge
r = run(f)
check("shiny black balloon found (not the dark clothes)",
      r["target"] is not None and abs(r["target"]["center"][0] - 380) < 20)

r = run(balloon(wall(BEIGE), gray=True))
check("shiny balloon that looks gray on camera is found", r["target"] is not None)

r = run(fingers(balloon(wall(BEIGE))))
check("hand on balloon -> blocked and counts as a person",
      r["hand"] and r["person_in_view"] and not r["ready"])

for name, color in [("beige", BEIGE), ("light-gray", (175, 175, 178)), ("white", (235, 235, 238))]:
    check(f"empty {name} wall -> no target", run(wall(color))["target"] is None)

blinds = wall((200, 200, 203))
for x in range(0, 640, 40):   # white vertical blinds with soft gray shading
    for dx in range(40):
        shade = int(160 + 45 * abs(dx - 20) / 20)
        blinds[:, x + dx] = (shade, shade, shade + 2)
check("white blinds -> no target", run(blinds)["target"] is None)
r = run(balloon(blinds.copy(), c=(320, 220)))
check("balloon in front of white blinds -> found",
      r["target"] is not None and abs(r["target"]["center"][0] - 320) < 20)

# ---- countdown ----
centered = balloon(wall(BEIGE), c=(320, 240))
t = Tracker()
t.armed = True
seen = []
for i in range(40):                         # 0.0 .. 3.9 s
    r = t.step(centered.copy(), now=i * 0.1)
    seen.append((round(i * 0.1, 1), r["countdown"], r["laser_on"]))
counts = [c for _, c, _ in seen if c is not None]
check("countdown shows 3, 2, 1 in order", sorted(set(counts), reverse=True) == [3, 2, 1]
      and counts == sorted(counts, reverse=True))
check("laser stays off during the countdown", not any(l for s, c, l in seen if c is not None))
check("laser on after countdown when armed and clear", seen[-1][2] is True)

t.armed = False
check("disarmed -> laser off even when ready", not t.step(centered.copy(), now=4.0)["laser_on"])

# a hand appearing resets the countdown immediately
t2 = Tracker()
t2.armed = True
for i in range(15):
    t2.step(centered.copy(), now=i * 0.1)
r = t2.step(fingers(centered.copy(), x=270, y=280), now=1.6)
check("hand appears mid-countdown -> countdown reset, laser off",
      r["countdown"] is None and not r["ready"] and not r["laser_on"])

# ---- overlay draws without crashing, green circle when ready ----
img = centered.copy()
r = t.step(img, now=5.0)
hud.draw(img, t, r)
check("overlay draws", img.shape == centered.shape)
check("circle is green when ready", r["ready"])

print()
print("ALL PASSED" if not failures else f"{len(failures)} FAILED: {failures}")
sys.exit(1 if failures else 0)
