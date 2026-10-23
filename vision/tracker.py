"""Per-frame logic: find target and people, aim, run the 3-2-1 countdown."""

import math
import time

import cv2

from . import config as cfg
from .people import PersonDetector, hair_box, skin_fraction, skin_mask
from .target import find_target


class Tracker:
    def __init__(self, gain=0.03, invert_pan=False, invert_tilt=False):
        self.people_det = PersonDetector()
        self.vmax = cfg.DARK_V_MAX
        self.pan, self.tilt = 90.0, 90.0
        self.armed = False
        self.frame_i = 0
        self.people = []
        self.last_person_frame = -10 ** 9
        self.last_pos = None
        self.gain = gain
        self.pan_dir = 1 if invert_pan else -1
        self.tilt_dir = -1 if invert_tilt else 1
        self.ready_since = None       # when the countdown started
        self.last_locked_t = -1e9

    def step(self, frame, now=None):
        """Process one frame and return a result dict (no drawing here)."""
        now = time.monotonic() if now is None else now
        h, w = frame.shape[:2]
        cx0, cy0 = w // 2, h // 2
        blur = cv2.GaussianBlur(frame, (7, 7), 0)
        hsv = cv2.cvtColor(blur, cv2.COLOR_BGR2HSV)

        if self.frame_i % cfg.PERSON_EVERY_N == 0:
            self.people = self.people_det.detect(frame)
            if self.people:
                self.last_person_frame = self.frame_i

        exclude = [hair_box(b, w, h) for b in self.people if b[0] == "face"]
        target, mask = find_target(hsv, self.vmax, exclude, self.last_pos)

        hand = False
        if target is not None:
            hand = skin_fraction(skin_mask(blur), target["ellipse"]) > cfg.HAND_SKIN_FRAC
            if hand:
                self.last_person_frame = self.frame_i   # a hand means a person
        person_in_view = (self.frame_i - self.last_person_frame) <= cfg.PERSON_HOLD_FRAMES

        locked = False
        if target is not None and not hand:
            x, y = target["center"]
            err_x, err_y = x - cx0, y - cy0
            if abs(err_x) > cfg.DEADZONE_PX:
                self.pan += self.pan_dir * self.gain * err_x
            if abs(err_y) > cfg.DEADZONE_PX:
                self.tilt += self.tilt_dir * self.gain * err_y
            self.pan = max(cfg.PAN_MIN, min(cfg.PAN_MAX, self.pan))
            self.tilt = max(cfg.TILT_MIN, min(cfg.TILT_MAX, self.tilt))
            locked = abs(err_x) < cfg.LOCK_PX and abs(err_y) < cfg.LOCK_PX
            self.last_pos = (x, y)
        elif target is None:
            self.last_pos = None

        # ---- countdown ----
        # Ready = locked on a clear target, no hand on it, no person in view.
        # A person or hand resets the countdown immediately; a brief wobble
        # off-center (under LOCK_GRACE_S) does not.
        clear = target is not None and not hand and not person_in_view
        if clear and locked:
            self.last_locked_t = now
            if self.ready_since is None:
                self.ready_since = now
        elif not clear or (now - self.last_locked_t) > cfg.LOCK_GRACE_S:
            self.ready_since = None

        ready = self.ready_since is not None
        remaining = max(0.0, cfg.COUNTDOWN_S - (now - self.ready_since)) if ready else None
        countdown = math.ceil(remaining) if ready and remaining > 0 else None   # 3, 2, 1
        fire_ok = ready and remaining == 0.0 and locked

        # Laser fires only when armed, countdown finished, locked, no person.
        laser_on = self.armed and fire_ok

        self.frame_i += 1
        return {"target": target, "hand": hand, "person_in_view": person_in_view,
                "locked": locked, "ready": ready, "countdown": countdown,
                "fire_ok": fire_ok, "laser_on": laser_on, "mask": mask,
                "center": (cx0, cy0)}
