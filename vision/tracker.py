"""Per-frame logic: find target and people, aim, run the 3-2-1 countdown."""

import math
import time

import cv2

from . import config as cfg
from .lighting import limits, scene_brightness
from .people import (PersonDetector, boxes_overlap, hair_box, keep_out_box,
                     skin_fraction, skin_mask, skin_near_fraction)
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
        # Balloon right of the aim point -> turn right (pan down);
        # balloon above it -> look up (tilt up). See config.py for the angle convention.
        self.pan_dir = 1 if invert_pan else -1
        self.tilt_dir = 1 if invert_tilt else -1
        self.ready_since = None       # when the countdown started
        self.last_locked_t = -1e9
        self.scene_v = None           # how bright the room looks (0-255), smoothed
        self.search = True            # sweep to find the balloon when none is seen
        self.lost_since = None        # when the balloon was last lost
        self.search_dir = 1
        self.search_row = 0
        self.last_t = None

    def _hand_at_target(self, blur, ellipse):
        """True if a hand is on the balloon, or right next to it (holding the
        knot or string)."""
        skin = skin_mask(blur)
        if skin_fraction(skin, ellipse) > cfg.HAND_SKIN_FRAC:
            return True
        near = skin_near_fraction(skin, ellipse, cfg.KEEP_OUT_SCALE)
        # A zone that is almost all "skin" is a beige wall or wood, not a hand.
        return cfg.NEAR_SKIN_FRAC < near < cfg.NEAR_SKIN_MAX

    def step(self, frame, now=None):
        """Process one frame and return a result dict (no drawing here)."""
        now = time.monotonic() if now is None else now
        dt = 0.0 if self.last_t is None else min(max(now - self.last_t, 0.0), 0.1)
        self.last_t = now
        h, w = frame.shape[:2]
        cx0, cy0 = w // 2 + cfg.AIM_DX, h // 2 + cfg.AIM_DY      # where the laser points
        blur = cv2.GaussianBlur(frame, (7, 7), 0)
        hsv = cv2.cvtColor(blur, cv2.COLOR_BGR2HSV)

        # ---- lighting ----
        v_now = scene_brightness(hsv)
        self.scene_v = v_now if self.scene_v is None else 0.7 * self.scene_v + 0.3 * v_now
        too_dark = self.scene_v < cfg.TOO_DARK_V
        lim = limits(self.scene_v, self.vmax)

        # ---- people and target ----
        if self.frame_i % cfg.PERSON_EVERY_N == 0:
            self.people = self.people_det.detect(frame)
            if self.people:
                self.last_person_frame = self.frame_i

        exclude = [hair_box(b, w, h) for b in self.people if b[0] == "face"]
        target, mask = find_target(hsv, lim, exclude, self.last_pos)

        # Human too close = a hand on or next to the balloon, or a detected
        # person inside the keep-out zone around it.
        hand = too_close = False
        if target is not None:
            hand = self._hand_at_target(blur, target["ellipse"])
            if hand:
                self.last_person_frame = self.frame_i   # a hand means a person
            zone = keep_out_box(target["ellipse"], cfg.KEEP_OUT_SCALE)
            too_close = hand or any(boxes_overlap(zone, p[1:]) for p in self.people)
        person_in_view = (self.frame_i - self.last_person_frame) <= cfg.PERSON_HOLD_FRAMES

        # ---- aiming (paused while a hand is at the balloon) ----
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

        # ---- searching (no balloon for a while): sweep row by row ----
        searching = False
        if target is not None:
            self.lost_since = None
        else:
            if self.lost_since is None:
                self.lost_since = now
            if self.search and now - self.lost_since > cfg.SEARCH_AFTER_S:
                searching = True
                lo, hi = cfg.SEARCH_PAN
                self.pan += self.search_dir * cfg.SEARCH_SPEED * dt
                if self.pan >= hi or self.pan <= lo:
                    self.pan = max(lo, min(hi, self.pan))
                    self.search_dir *= -1
                    self.search_row = (self.search_row + 1) % len(cfg.SEARCH_TILTS)
                goal = cfg.SEARCH_TILTS[self.search_row]
                step = cfg.SEARCH_SPEED * dt
                self.tilt += max(-step, min(step, goal - self.tilt))
        self.pan = max(cfg.PAN_MIN, min(cfg.PAN_MAX, self.pan))
        self.tilt = max(cfg.TILT_MIN, min(cfg.TILT_MAX, self.tilt))
        aim_too_low = self.tilt < cfg.FIRE_TILT_MIN

        # ---- countdown ----
        # Clear = a target, nobody too close, no person in view, enough light.
        # Anything else resets the countdown immediately; a brief wobble
        # off-center (under LOCK_GRACE_S) does not.
        clear = (target is not None and not too_close and not person_in_view
                 and not too_dark)
        if clear and locked:
            self.last_locked_t = now
            if self.ready_since is None:
                self.ready_since = now
        elif not clear or (now - self.last_locked_t) > cfg.LOCK_GRACE_S:
            self.ready_since = None

        ready = self.ready_since is not None      # countdown running or finished
        remaining = max(0.0, cfg.COUNTDOWN_S - (now - self.ready_since)) if ready else None
        countdown = math.ceil(remaining) if ready and remaining > 0 else None   # 3, 2, 1
        fire_ok = ready and remaining == 0.0 and locked

        # Laser fires only when armed, countdown finished, locked, nobody near,
        # and not aimed down into the turret or the table.
        laser_on = self.armed and fire_ok and not aim_too_low

        self.frame_i += 1
        return {"target": target, "hand": hand, "too_close": too_close,
                "person_in_view": person_in_view, "too_dark": too_dark,
                "scene_v": self.scene_v, "limits": lim,
                "locked": locked, "ready": ready, "countdown": countdown,
                "fire_ok": fire_ok, "laser_on": laser_on, "mask": mask,
                "searching": searching, "aim_too_low": aim_too_low,
                "center": (cx0, cy0)}
