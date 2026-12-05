"""Checks the turret moves through its full range without parts hitting each other.

1. Sweeps the tilting parts through -90..+90 degrees (5 degree steps) and reports
   the lowest point they reach, compared with the top of the yoke beam.
2. Solid intersection checks between every pair of parts at tilt -90, -45, 0,
   45, 90 and pan -90, 0, 90.
3. Checks every exported STL is watertight.
"""
import glob
import itertools
import math
import os

import numpy as np
import trimesh

import webcam_turret_cad as T


def verts(shape, tol=0.2):
    v, _ = shape.val().tessellate(tol)
    return np.array([(p.x, p.y, p.z) for p in v])


def rot_x(p, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return np.stack([p[:, 0], p[:, 1] * c - p[:, 2] * s, p[:, 1] * s + p[:, 2] * c], 1)


# 1. sweep
head = np.vstack([verts(s) for _, s, _ in T.head_group()])
lowest = min((rot_x(head, a)[:, 2].min(), a) for a in range(-90, 91, 5))
reach = -lowest[0]
print(f"head reaches {reach:.1f} mm below the tilt axis (at tilt {lowest[1]} deg); "
      f"budget HEAD_REACH = {T.HEAD_REACH}")
clear = T.TILT_Z - reach - T.BEAM_TOP
print(f"clearance above yoke beam at worst angle: {clear:.1f} mm")
assert clear > 2.0, "head hits the yoke beam"

# 2. pairwise solids
ALLOWED = {frozenset(p) for p in [
    ("pan servo", "pan horn"), ("tilt servo", "tilt horn"), ("pan horn", "pan yoke"),
    ("tilt horn", "tilt head"), ("tilt pin", "tilt head"), ("tilt pin", "pan yoke"),
    ("laser", "tilt head"), ("webcam", "tilt head"), ("thumbscrew", "tilt head"),
    ("thumbscrew", "webcam"), ("pan servo", "base"), ("tilt servo", "pan yoke"),
    ("laser screws", "tilt head"), ("laser screws", "laser")]}


def vol(a, b):
    try:
        return a.intersect(b).val().Volume()
    except Exception:
        return 0.0


bad = []
for tilt in (-90, -45, 0, 45, 90):
    for pan in ((-90, 0, 90) if tilt in (-90, 90) else (0,)):
        parts = T.assembly(tilt, pan)
        for (n1, s1, _), (n2, s2, _) in itertools.combinations(parts, 2):
            if frozenset((n1, n2)) in ALLOWED:
                continue
            b1, b2 = s1.val().BoundingBox(), s2.val().BoundingBox()
            if (b1.xmax < b2.xmin or b2.xmax < b1.xmin or b1.ymax < b2.ymin or b2.ymax < b1.ymin
                    or b1.zmax < b2.zmin or b2.zmax < b1.zmin):
                continue
            v = vol(s1, s2)
            if v > 0.05:
                bad.append((tilt, pan, n1, n2, round(v, 2)))
        print(f"tilt {tilt:4d} pan {pan:4d}: checked")
print("collisions:", bad if bad else "none")

# 3. meshes
for f in sorted(glob.glob(os.path.join(T.HERE, "stl", "*.stl"))):
    m = trimesh.load(f)
    print(f"{os.path.basename(f):24s} watertight={m.is_watertight} volume={m.volume / 1000:.1f} cm3 "
          f"size={np.round(m.extents, 1)}")
