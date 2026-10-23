"""Drawing the overlay (circles, boxes, status text, countdown) on the frame."""

import cv2

from . import config as cfg

FONT = cv2.FONT_HERSHEY_SIMPLEX


def _text_top_right(frame, text, scale, color, thickness, margin=12):
    (tw, th), _ = cv2.getTextSize(text, FONT, scale, thickness)
    x = frame.shape[1] - tw - margin
    y = th + margin
    cv2.putText(frame, text, (x, y), FONT, scale, (0, 0, 0), thickness + 4)   # outline
    cv2.putText(frame, text, (x, y), FONT, scale, color, thickness)


def draw(frame, tracker, res):
    h = frame.shape[0]
    target, hand = res["target"], res["hand"]

    # Target: orange = hand on it, green = ready to shoot, yellow = tracking
    if target is not None:
        if hand:
            color = cfg.ORANGE
        elif res["ready"]:
            color = cfg.GREEN
        else:
            color = cfg.YELLOW
        cv2.ellipse(frame, target["ellipse"], color, 3 if res["ready"] else 2)
        cv2.circle(frame, target["center"], 5, cfg.RED, -1)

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
            cv2.putText(frame, "press a to arm", (frame.shape[1] - 170, 75),
                        FONT, 0.5, cfg.GREEN, 1)

    # Status lines, top-left
    if target is None:
        status, scol = "NO TARGET", cfg.WHITE
    elif hand:
        status, scol = "HAND ON TARGET - BLOCKED", cfg.ORANGE
    elif res["ready"]:
        status, scol = "READY", cfg.GREEN
    else:
        status, scol = ("LOCKED" if res["locked"] else "TRACKING"), cfg.WHITE
    cv2.putText(frame, f"{status}  pan={int(tracker.pan)} tilt={int(tracker.tilt)}",
                (10, 25), FONT, 0.6, scol, 2)
    arm_txt = "LASER ARMED" if tracker.armed else "laser disarmed"
    cv2.putText(frame, arm_txt, (10, 50), FONT, 0.6,
                cfg.RED if tracker.armed else cfg.GRAY, 2)
    if res["person_in_view"]:
        cv2.putText(frame, "PERSON IN VIEW - LASER OFF", (10, 80), FONT, 0.7, cfg.RED, 2)
    cv2.putText(frame, f"dark <= {tracker.vmax}  gray sat <= {cfg.NEUTRAL_S_MAX}",
                (10, h - 12), FONT, 0.5, cfg.WHITE, 1)
