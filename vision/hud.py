"""Drawing the overlay (circles, boxes, status text, countdown) on the frame."""

import cv2

from . import config as cfg

FONT = cv2.FONT_HERSHEY_SIMPLEX


def _text(frame, text, pos, scale, color, thickness):
    """Text with a black outline, so it stays readable on a white wall."""
    cv2.putText(frame, text, pos, FONT, scale, (0, 0, 0), thickness + 3)
    cv2.putText(frame, text, pos, FONT, scale, color, thickness)


def _text_top_right(frame, text, scale, color, thickness, margin=12):
    (tw, th), _ = cv2.getTextSize(text, FONT, scale, thickness)
    _text(frame, text, (frame.shape[1] - tw - margin, th + margin), scale, color, thickness)


def draw(frame, tracker, res):
    h = frame.shape[0]
    target, too_close = res["target"], res["too_close"]

    # Target: orange = human too close, green = counting down / ready, yellow = tracking
    if target is not None:
        if too_close:
            color = cfg.ORANGE
        elif res["ready"]:
            color = cfg.GREEN
        else:
            color = cfg.YELLOW
        cv2.ellipse(frame, target["ellipse"], color, 3 if res["ready"] else 2)
        cv2.circle(frame, target["center"], 5, cfg.RED, -1)
        if too_close:   # thin outer ring = the keep-out zone
            (cx, cy), (a1, a2), ang = target["ellipse"]
            zone = ((cx, cy), (a1 * cfg.KEEP_OUT_SCALE, a2 * cfg.KEEP_OUT_SCALE), ang)
            cv2.ellipse(frame, zone, cfg.ORANGE, 1)

    for (kind, px, py, pw, ph) in tracker.people:
        cv2.rectangle(frame, (px, py), (px + pw, py + ph), cfg.RED, 2)
        cv2.putText(frame, kind, (px, max(15, py - 5)), FONT, 0.5, cfg.RED, 1)
    cv2.drawMarker(frame, res["center"], cfg.WHITE, cv2.MARKER_CROSS, 20, 1)

    # Countdown in the top-right corner: 3, 2, 1, then FIRE / READY
    if res["countdown"] is not None:
        _text_top_right(frame, str(res["countdown"]), 2.5, cfg.GREEN, 6)
    elif res["fire_ok"]:
        if tracker.armed:
            _text_top_right(frame, "FIRE", 1.6, cfg.RED, 4)
        else:
            _text_top_right(frame, "READY", 1.2, cfg.GREEN, 3)
            _text(frame, "press a to arm", (frame.shape[1] - 170, 75), 0.5, cfg.GREEN, 1)

    # Status lines, top-left
    if target is None:
        status, scol = ("SEARCHING" if res.get("searching") else "NO TARGET"), cfg.WHITE
    elif too_close:
        status, scol = "HUMAN TOO CLOSE - LASER BLOCKED", cfg.ORANGE
    elif res["fire_ok"]:
        status, scol = "READY", cfg.GREEN
    elif res["ready"]:
        status, scol = "COUNTING DOWN", cfg.GREEN
    else:
        status, scol = ("LOCKED" if res["locked"] else "TRACKING"), cfg.WHITE
    _text(frame, f"{status}  pan={int(tracker.pan)} tilt={int(tracker.tilt)}",
          (10, 25), 0.6, scol, 2)
    arm_txt = "LASER ARMED" if tracker.armed else "laser disarmed"
    _text(frame, arm_txt, (10, 50), 0.6, cfg.RED if tracker.armed else cfg.GRAY, 2)
    if res["person_in_view"]:
        _text(frame, "PERSON IN VIEW - LASER OFF", (10, 80), 0.7, cfg.RED, 2)
    if res["too_dark"]:
        _text(frame, "TOO DARK - LASER OFF", (10, 110), 0.7, cfg.RED, 2)
    if res.get("aim_too_low"):
        _text(frame, "AIMED TOO LOW - LASER OFF", (10, 140), 0.7, cfg.RED, 2)

    # Bottom line: the brightness limits in use right now (they shrink in a dim room)
    dark_max, gloss_max, _ = res["limits"]
    _text(frame, f"scene {int(res['scene_v'])}  dark <= {int(dark_max)}  "
                 f"gray <= {int(gloss_max)} (sat <= {cfg.NEUTRAL_S_MAX})",
          (10, h - 12), 0.5, cfg.WHITE, 1)
