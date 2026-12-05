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
WHITE = (235, 235, 238)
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


def dim(f, k):
    """The same picture in a dim room: k = fraction of normal brightness, plus camera noise."""
    return np.clip(f.astype(np.float32) * k + rng.normal(0, 5, f.shape), 0, 255).astype(np.uint8)


def run(frame, steps=3, people=None):
    """Run a few frames. people = pretend the person detector saw these boxes."""
    t = Tracker()
    if people is not None:
        t.people_det.detect = lambda _frame: people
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
check("hand on balloon -> human too close, counts as a person, blocked",
      r["too_close"] and r["person_in_view"] and not r["ready"])

for name, color in [("beige", BEIGE), ("light-gray", (175, 175, 178)), ("white", WHITE)]:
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

r = run(balloon(wall((175, 175, 178)), c=(320, 220)))
check("balloon in front of a light-gray wall -> found",
      r["target"] is not None and abs(r["target"]["center"][0] - 320) < 20)

# ---- dim light ----
for pct in (60, 30):
    r = run(dim(balloon(wall(WHITE), c=(320, 220)), pct / 100))
    check(f"room at {pct}% brightness -> balloon still found, not too dark",
          r["target"] is not None and abs(r["target"]["center"][0] - 320) < 20 and not r["too_dark"])
    check(f"room at {pct}% brightness, empty white wall -> no target",
          run(dim(wall(WHITE), pct / 100))["target"] is None)
r = run(dim(balloon(wall(BEIGE), c=(320, 220)), 0.3))
check("dim beige room -> balloon still found", r["target"] is not None)

very_dark = dim(balloon(wall(WHITE), c=(320, 240)), 0.12)
t = Tracker()
t.armed = True
results = [t.step(very_dark.copy(), now=i * 0.1) for i in range(40)]
check("almost no light -> TOO DARK, countdown never starts, laser stays off",
      all(r["too_dark"] and not r["ready"] and not r["laser_on"] for r in results))

# ---- human too close ----
holding = balloon(wall(WHITE), c=(320, 220))
for i in range(4):   # fingers just under the balloon, holding the knot (not on the balloon)
    cv2.rectangle(holding, (280 + i * 22, 330), (298 + i * 22, 410), (120, 160, 215), -1)
r = run(holding)
check("hand holding the knot (next to, not on, the balloon) -> human too close, blocked",
      r["too_close"] and r["person_in_view"] and not r["ready"])

r = run(balloon(wall(WHITE), c=(320, 220)), people=[("upper body", 380, 120, 150, 300)])
check("person right next to the balloon -> human too close", r["too_close"] and not r["ready"])
r = run(balloon(wall(WHITE), c=(200, 220), ax=(40, 50)), people=[("body", 500, 100, 120, 350)])
check("person in view but far from the balloon -> person in view, not 'too close'",
      r["person_in_view"] and not r["too_close"] and not r["ready"])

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
img = holding.copy()
t3 = Tracker()
hud.draw(img, t3, t3.step(img.copy(), now=0.0))
img = very_dark.copy()
hud.draw(img, t3, t3.step(img.copy(), now=0.1))
check("overlay draws the 'too close' and 'too dark' warnings", img.shape == very_dark.shape)

# ---- full range, searching, aim limits ----
from vision import config as cfg  # noqa: E402

t = Tracker()
f_up = balloon(wall(BEIGE), c=(320, 120), ax=(60, 75))
t.step(f_up.copy(), now=0.0)
r = t.step(f_up.copy(), now=0.1)
check("balloon above the aim point -> tilt goes up (higher number)", t.tilt > 90)
t = Tracker()
f_right = balloon(wall(BEIGE), c=(480, 240), ax=(60, 75))
t.step(f_right.copy(), now=0.0)
t.step(f_right.copy(), now=0.1)
check("balloon right of the aim point -> pan turns right (lower number)", t.pan < 90)

empty = wall(BEIGE)
t = Tracker()
pans, tilts, lasers = [], [], []
t.armed = True
for i in range(400):                      # 40 s with nothing in view
    r = t.step(empty.copy(), now=i * 0.1)
    pans.append(t.pan)
    tilts.append(t.tilt)
    lasers.append(r["laser_on"])
check("no balloon -> searching sweeps left and right",
      r["searching"] and min(pans) <= cfg.SEARCH_PAN[0] + 1 and max(pans) >= cfg.SEARCH_PAN[1] - 1)
check("searching visits more than one tilt row", max(tilts) - min(tilts) >= 10)
check("laser never on while searching", not any(lasers))
t.search = False
p0 = t.pan
t.step(empty.copy(), now=40.1)
check("searching switched off -> turret holds still", t.pan == p0)

t = Tracker()
t.armed = True
t.tilt = cfg.FIRE_TILT_MIN - 10            # aimed down at the table
seen = [t.step(centered.copy(), now=i * 0.1) for i in range(40)]
check("aimed too low -> laser stays off even when locked and ready",
      not any(r["laser_on"] for r in seen) and seen[-1]["aim_too_low"])
check("angle limits are the full 0-180", (cfg.PAN_MIN, cfg.PAN_MAX, cfg.TILT_MIN, cfg.TILT_MAX) == (0, 180, 0, 180))

print()
print("ALL PASSED" if not failures else f"{len(failures)} FAILED: {failures}")
sys.exit(1 if failures else 0)
