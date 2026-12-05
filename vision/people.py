"""Finding people (whole or partial) so the laser never fires at anyone."""

import cv2
import numpy as np


def skin_mask(bgr):
    """White = skin-colored pixels."""
    ycrcb = cv2.cvtColor(bgr, cv2.COLOR_BGR2YCrCb)
    m = cv2.inRange(ycrcb, (40, 140, 80), (255, 175, 130))
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    return cv2.morphologyEx(m, cv2.MORPH_OPEN, k)


def _ellipse_region(shape, ellipse, scale):
    """True inside the ellipse, grown or shrunk by scale."""
    (cx, cy), (a1, a2), ang = ellipse
    m = np.zeros(shape, np.uint8)
    cv2.ellipse(m, ((cx, cy), (a1 * scale, a2 * scale), ang), 255, -1)
    return m > 0


def _fraction(skin, region):
    n = int(region.sum())
    if n == 0:
        return 0.0
    return float((skin[region] > 0).sum()) / n


def skin_fraction(skin, ellipse):
    """Fraction of the target's area covered by skin (a hand on it)."""
    return _fraction(skin, _ellipse_region(skin.shape, ellipse, 0.9))


def skin_near_fraction(skin, ellipse, zone_scale):
    """Fraction of the ring just around the target covered by skin
    (a hand holding the knot or string)."""
    ring = (_ellipse_region(skin.shape, ellipse, zone_scale)
            & ~_ellipse_region(skin.shape, ellipse, 1.1))
    return _fraction(skin, ring)


def keep_out_box(ellipse, zone_scale):
    """Square (x, y, w, h) around the target's keep-out zone."""
    (cx, cy), (a1, a2), _ = ellipse
    r = zone_scale * max(a1, a2) / 2
    return (cx - r, cy - r, 2 * r, 2 * r)


def boxes_overlap(a, b):
    """True if two (x, y, w, h) boxes overlap."""
    return (a[0] < b[0] + b[2] and b[0] < a[0] + a[2]
            and a[1] < b[1] + b[3] and b[1] < a[1] + a[3])


def hair_box(box, fw, fh):
    """Grow a face box to cover hair, so dark hair isn't mistaken for a balloon."""
    _, x, y, w, h = box
    nx, ny = int(x - 0.25 * w), int(y - 0.6 * h)
    nw, nh = int(w * 1.5), int(h * 1.8)
    nx, ny = max(0, nx), max(0, ny)
    return (nx, ny, min(nw, fw - nx), min(nh, fh - ny))


class PersonDetector:
    """Full body (HOG), faces (front + both sides) and upper bodies."""

    def __init__(self):
        self.hog = cv2.HOGDescriptor()
        self.hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
        base = cv2.data.haarcascades
        self.face = self._load(base + "haarcascade_frontalface_default.xml")
        self.profile = self._load(base + "haarcascade_profileface.xml")
        self.upper = self._load(base + "haarcascade_upperbody.xml")

    @staticmethod
    def _load(path):
        c = cv2.CascadeClassifier(path)
        return None if c.empty() else c

    def detect(self, frame):
        """Return a list of (kind, x, y, w, h) in full-frame coordinates."""
        scale = 400.0 / frame.shape[1]
        small = cv2.resize(frame, None, fx=scale, fy=scale)
        gray = cv2.equalizeHist(cv2.cvtColor(small, cv2.COLOR_BGR2GRAY))
        sw = gray.shape[1]
        found = []

        rects, _ = self.hog.detectMultiScale(small, winStride=(8, 8), padding=(8, 8), scale=1.05)
        found += [("body", *r) for r in rects]
        if self.face is not None:
            found += [("face", *r) for r in
                      self.face.detectMultiScale(gray, 1.1, 5, minSize=(24, 24))]
        if self.profile is not None:
            found += [("face", *r) for r in
                      self.profile.detectMultiScale(gray, 1.1, 5, minSize=(24, 24))]
            flipped = cv2.flip(gray, 1)   # profile cascade only sees one side
            for (x, y, w, h) in self.profile.detectMultiScale(flipped, 1.1, 5, minSize=(24, 24)):
                found.append(("face", sw - x - w, y, w, h))
        if self.upper is not None:
            found += [("upper body", *r) for r in
                      self.upper.detectMultiScale(gray, 1.05, 4, minSize=(60, 60))]

        return [(k, int(x / scale), int(y / scale), int(w / scale), int(h / scale))
                for (k, x, y, w, h) in found]
