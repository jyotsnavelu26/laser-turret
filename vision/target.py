"""Finding the black balloon in a frame."""

import math

import cv2
import numpy as np

from . import config as cfg


def _ell(n):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))


def target_mask(hsv, limits, exclude_boxes):
    """Return (mask for display, list of candidate contours).

    limits = (dark_max, gloss_max, core_max) from lighting.limits().

    1. keep pixels that are truly dark OR colorless gray (shiny black)
    2. split blobs that touch (balloon against a gray shirt): shrink the mask
       so thin links vanish, then grow each piece back inside the mask
    3. fill glare holes inside each piece separately, so neighbours never merge
    """
    dark_max, gloss_max, _ = limits
    v, sat = hsv[:, :, 2], hsv[:, :, 1]
    raw = (v <= dark_max) | ((sat <= cfg.NEUTRAL_S_MAX) & (v <= gloss_max))
    mask = np.where(raw, 255, 0).astype(np.uint8)
    for (x, y, w, h) in exclude_boxes:
        mask[max(0, y):y + h, max(0, x):x + w] = 0
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, _ell(5))      # specks
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, _ell(5))     # pinholes

    k = _ell(2 * cfg.SPLIT_PX + 1)
    cores = cv2.erode(mask, k)
    n, labels, stats, _ = cv2.connectedComponentsWithStats(cores)
    filled = np.zeros_like(mask)
    contours = []
    for label in range(1, n):
        if stats[label, cv2.CC_STAT_AREA] < cfg.MIN_AREA / 20:
            continue
        core = np.where(labels == label, 255, 0).astype(np.uint8)
        piece = cv2.bitwise_and(cv2.dilate(core, k), mask)
        piece = cv2.morphologyEx(piece, cv2.MORPH_CLOSE, _ell(cfg.GLARE_CLOSE_PX))
        cs, _ = cv2.findContours(piece, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not cs:
            continue
        c = max(cs, key=cv2.contourArea)
        cv2.drawContours(filled, [c], -1, 255, cv2.FILLED)   # fill glare spots
        contours.append(c)
    return filled, contours


def find_target(hsv, limits, exclude_boxes, last_pos):
    """Return (target dict or None, mask)."""
    h, w = hsv.shape[:2]
    max_area = cfg.MAX_AREA_FRAC * h * w
    mask, contours = target_mask(hsv, limits, exclude_boxes)
    core_max = limits[2]
    best, best_score = None, 0.0
    for c in contours:
        area = cv2.contourArea(c)
        if area < cfg.MIN_AREA or area > max_area or len(c) < 5:
            continue
        # Judge shape on the convex hull, so glare notches and fingers
        # cutting into the edge don't ruin the roundness score.
        hull = cv2.convexHull(c)
        hull_area = cv2.contourArea(hull)
        hull_perim = cv2.arcLength(hull, True)
        if hull_area <= 0 or hull_perim <= 0:
            continue
        circ = 4 * math.pi * hull_area / (hull_perim * hull_perim)
        solidity = area / hull_area
        if circ < cfg.MIN_CIRCULARITY or solidity < cfg.MIN_SOLIDITY:
            continue
        ellipse = cv2.fitEllipse(hull if len(hull) >= 5 else c)
        (ex, ey), (a1, a2), _ = ellipse
        if min(a1, a2) <= 0 or max(a1, a2) / min(a1, a2) > cfg.MAX_ASPECT:
            continue

        # Must have a truly dark core, so pale gray things (blinds, walls,
        # a light shirt) are rejected even if they're colorless and round.
        blob = np.zeros((h, w), np.uint8)
        cv2.drawContours(blob, [c], -1, 255, cv2.FILLED)
        dark10 = float(np.percentile(hsv[:, :, 2][blob > 0], 10))
        if dark10 > core_max:
            continue

        score = area * circ * solidity
        bx, by, bw, bh = cv2.boundingRect(c)
        if bx <= 2 or by <= 2 or bx + bw >= w - 2 or by + bh >= h - 2:
            score *= cfg.EDGE_PENALTY
        if last_pos is not None:   # prefer the thing we were already tracking
            d = math.hypot(ex - last_pos[0], ey - last_pos[1])
            score *= 1.0 + 0.5 * max(0.0, 1.0 - d / 150.0)
        if score > best_score:
            best_score = score
            best = {"center": (int(ex), int(ey)), "ellipse": ellipse,
                    "area": area, "circ": circ, "solidity": solidity,
                    "dark10": dark10}
    return best, mask
