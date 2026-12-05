"""
Laser turret, servo version: 3D-printable parts (CadQuery).

Bought parts it is built around:
  - 2 x MG90D / MG90S micro servos (22.8 x 12.2 mm body, tabs 32.2 mm, holes 27.8 mm apart)
  - 12 mm x 34 mm laser module (Q-BAIHE 650MD-200-3.7V)
  - a USB webcam up to 80 mm wide, strapped to the head
  - the plastic horn that comes with each servo (the double-arm or cross horn)

Run:  python servo_turret_cad.py   -> writes stl/*.stl
Every size is a parameter below. Measure your servo and laser, change the
numbers if they differ, and run again.

Coordinates: base top surface is near z = 9.4, pan axis is the Z axis,
the turret looks along +Y, tilt axis is parallel to X. Sizes in mm.
"""

import math
import os

import cadquery as cq

# Which camera? "webcam" = USB webcam strapped to the tilt head (moves with the laser).
#               "laptop" = the laptop's own camera stays still; the head only carries the laser.
CAMERA = os.environ.get("TURRET_CAMERA", "webcam")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stl" if CAMERA == "webcam" else "stl_laptop_camera")

# ---- bought parts -----------------------------------------------------------
SV_L, SV_W = 22.8, 12.2        # servo body length, width
SV_TAB_SPAN = 32.2             # tab tip to tab tip
SV_HOLE_SPAN = 27.8            # tab hole spacing
SV_TAB_T = 2.5                 # tab thickness
SV_BELOW_TAB = 15.9            # servo bottom to underside of tabs
SV_ABOVE_TAB = 4.3             # top of tabs to top of case
SV_SHAFT_END = 6.1             # shaft centre to the near end of the body
HORN_ABOVE_TAB = 9.9           # top of tabs to top face of the horn arms (horn pushed on)
HORN_LEN, HORN_W = 36.0, 6.6   # pocket for the horn arms (fits double-arm and cross horns)
HORN_HUB = 8.0
HORN_DEPTH = 2.2               # how deep the horn sits in the printed part
LASER_D, LASER_L = 12.0, 34.0
CAM_SPACE = 80.0 if CAMERA == "webcam" else 26.0   # room between the head's side plates

# ---- printing fits ----------------------------------------------------------
CLR = 0.2
M2_PILOT = 1.6                 # servo's own small screws bite into this
M3_HOLE, M3_NUT = 3.4, 5.8
PIN_D = 6.0                    # printed tilt pin
PIN_HOLE = 6.4                 # hole the pin turns in (yoke arm)
PIN_PRESS = 5.8                # hole the pin is pressed into (head)
KEY_HOLE = 12.3                # 12 mm key switch

# ---- layout -----------------------------------------------------------------
TAB_Z = 2.5                    # base: underside of the block the pan servo tabs screw up into
PLATE_T = 3.0
PLATE_TOP = 9.4                # base top surface
DISC_BOT = TAB_Z + HORN_ABOVE_TAB - HORN_DEPTH    # pan disc underside (0.8 above base top)
DISC_T, BEAM_T = 4.0, 5.0
DISC_D = 64.0
BEAM_TOP = DISC_BOT + DISC_T + BEAM_T
CHEEK_H = 36.0                 # side plate height (covers the horn)
PLAT_T = 4.0
LASER_Z = CHEEK_H / 2 - PLAT_T - 2 - LASER_D / 2 - 4    # laser axis height above the tilt axis
CLAMP_Y0, CLAMP_Y1 = 4.0, 28.0     # laser clamp, along Y (forward of the tilt axis)
HEAD_DROP = 29.0               # head's lowest point below the tilt axis (side plate corners)
TILT_Z = BEAM_TOP + HEAD_DROP + 7.0               # tilt axis height
CHEEK_T = 5.0
HEAD_X = CAM_SPACE / 2 + CHEEK_T                  # head outer faces at +-HEAD_X
ARM_L_T, ARM_R_T = 4.0, 6.0
ARM_L_OUT = -(HEAD_X + HORN_ABOVE_TAB - HORN_DEPTH)   # tilt servo tabs bear on this face
ARM_L_IN = ARM_L_OUT + ARM_L_T
ARM_R_IN = HEAD_X + 1.5
ARM_R_OUT = ARM_R_IN + ARM_R_T
ARM_Y0, ARM_Y1 = -24.0, 12.0
ARM_TOP = TILT_Z + SV_W / 2 + 6.0
BASE = 100.0
BASE_WALL = 3.0
BASE_BOT = -25.0


# ---- helpers ----------------------------------------------------------------
def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0).translate(
        ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def cyl_z(x, y, z0, z1, d):
    return cq.Workplane("XY").circle(d / 2).extrude(z1 - z0).translate((x, y, z0))


def cyl_x(x0, x1, y, z, d):
    return cq.Workplane("YZ").circle(d / 2).extrude(x1 - x0).translate((x0, y, z))


def cyl_y(y0, y1, x, z, d):
    return cq.Workplane("XZ").circle(d / 2).extrude(-(y1 - y0)).translate((x, y0, z))


def tear_x(x0, x1, y, z, d):
    """Hole along X with a pointed top, so it prints without support."""
    r = d / 2
    c = r * math.cos(math.radians(45))
    body = cq.Workplane("YZ").circle(r).extrude(x1 - x0)
    tip = cq.Workplane("YZ").polyline([(-c, c), (0, r * math.sqrt(2)), (c, c)]).close().extrude(x1 - x0)
    return body.union(tip).translate((x0, y, z))


def horn_pocket_z(z_face, up):
    """Cross-shaped pocket in a face normal to Z. up=True: pocket goes up from z_face."""
    z0, z1 = (z_face - 0.1, z_face + HORN_DEPTH) if up else (z_face - HORN_DEPTH, z_face + 0.1)
    p = box(-HORN_LEN / 2, HORN_LEN / 2, -HORN_W / 2, HORN_W / 2, z0, z1)
    p = p.union(box(-HORN_W / 2, HORN_W / 2, -HORN_LEN / 2, HORN_LEN / 2, z0, z1))
    return p.union(cyl_z(0, 0, z0, z1, HORN_HUB + 1))


def horn_pocket_x(x_face, y, z):
    """Same pocket in a face normal to X, going +X into the part."""
    x0, x1 = x_face - 0.1, x_face + HORN_DEPTH
    p = box(x0, x1, y - HORN_LEN / 2, y + HORN_LEN / 2, z - HORN_W / 2, z + HORN_W / 2)
    p = p.union(box(x0, x1, y - HORN_W / 2, y + HORN_W / 2, z - HORN_LEN / 2, z + HORN_LEN / 2))
    return p.union(cyl_x(x0, x1, y, z, HORN_HUB + 1))


# ---- 1. base ----------------------------------------------------------------
def make_base():
    """Hollow box, open at the bottom. Pan servo goes in from below, shaft up,
    tabs screwed up into two blocks under the top plate. Print upside down
    (top face on the bed): no supports."""
    h = BASE / 2
    b = box(-h, h, -h, h, BASE_BOT, PLATE_TOP)
    b = b.cut(box(-h + BASE_WALL, h - BASE_WALL, -h + BASE_WALL, h - BASE_WALL, BASE_BOT - 1, PLATE_TOP - PLATE_T))
    x0, x1 = -SV_SHAFT_END, SV_L - SV_SHAFT_END               # servo body, shaft at the origin
    xc = (x0 + x1) / 2
    for s in (-1, 1):                                           # blocks for the tabs
        xa = xc + s * SV_L / 2
        xb = xc + s * (SV_TAB_SPAN / 2 + 2.5)
        blk = box(min(xa, xb) + (0.2 if s > 0 else -0.2), max(xa, xb) + (0.2 if s > 0 else -0.2),
                  -SV_W / 2 - 1, SV_W / 2 + 1, TAB_Z, PLATE_TOP - PLATE_T + 0.01)
        b = b.union(blk)
        b = b.cut(cyl_z(xc + s * SV_HOLE_SPAN / 2, 0, TAB_Z - 1, PLATE_TOP - 1.0, M2_PILOT))
    b = b.cut(box(x0 - CLR, x1 + CLR, -SV_W / 2 - CLR, SV_W / 2 + CLR, TAB_Z - 1, PLATE_TOP + 1))   # body
    b = b.cut(cyl_z(0, 0, PLATE_TOP - PLATE_T - 1, PLATE_TOP + 1, 12))                               # horn hub
    b = b.cut(box(-8, 8, -h - 1, -h + BASE_WALL + 1, BASE_BOT - 1, BASE_BOT + 10))                  # cable slot (back)
    zk = (BASE_BOT + PLATE_TOP - PLATE_T) / 2
    b = b.cut(cq.Workplane("YZ").circle(KEY_HOLE / 2).extrude(BASE_WALL + 2).translate((h - BASE_WALL - 1, -20, zk)))
    for sx in (-1, 1):                                          # corner holes, screw down to a board
        for sy in (-1, 1):
            cx, cy = sx * (h - 7), sy * (h - 7)
            b = b.union(cyl_z(cx, cy, BASE_BOT, PLATE_TOP - PLATE_T + 0.01, 10))
            b = b.cut(cyl_z(cx, cy, BASE_BOT - 1, PLATE_TOP - 1.2, 3.6))
    return b


# ---- 2. pan yoke ------------------------------------------------------------
def make_yoke():
    """Disc on the pan servo horn, beam across, two arms. Tilt servo screws to
    the outside of the left arm; the printed pin turns in the right arm.
    Print as it stands (disc on the bed)."""
    y = cyl_z(0, 0, DISC_BOT, DISC_BOT + DISC_T, DISC_D)
    z1 = DISC_BOT + DISC_T
    y = y.union(box(ARM_L_OUT - 12, ARM_R_OUT + 12, ARM_Y0, ARM_Y1, z1 - 0.01, BEAM_TOP))
    y = y.union(box(ARM_L_OUT, ARM_L_IN, ARM_Y0, ARM_Y1, z1, ARM_TOP))
    y = y.union(box(ARM_R_IN, ARM_R_OUT, ARM_Y0, ARM_Y1, z1, ARM_TOP))
    for xa, xb in ((ARM_L_OUT, ARM_L_IN), (ARM_R_IN, ARM_R_OUT)):        # gussets
        for yy in (ARM_Y0, ARM_Y1 - 4):
            g = cq.Workplane("XZ").polyline([(0, 0), (12, 0), (0, 18)]).close().extrude(-4)
            g = g.mirror("YZ").translate((xa, yy, BEAM_TOP)) if xa < 0 else g.translate((xb, yy, BEAM_TOP))
            y = y.union(g)
    y = y.cut(horn_pocket_z(DISC_BOT, up=True))
    y = y.cut(cyl_z(0, 0, DISC_BOT - 1, BEAM_TOP + 1, 5))                       # horn screw access
    # tilt servo window in the left arm: body long axis along Y, body toward -Y
    wy0, wy1 = -(SV_L - SV_SHAFT_END) - CLR, SV_SHAFT_END + CLR
    y = y.cut(box(ARM_L_OUT - 1, ARM_L_IN + 1, wy0, wy1, TILT_Z - SV_W / 2 - CLR, TILT_Z + SV_W / 2 + CLR))
    yc = (-(SV_L - SV_SHAFT_END) + SV_SHAFT_END) / 2
    for s in (-1, 1):
        y = y.cut(cyl_x(ARM_L_OUT - 1, ARM_L_IN + 1, yc + s * SV_HOLE_SPAN / 2, TILT_Z, M2_PILOT))
    y = y.cut(tear_x(ARM_R_IN - 1, ARM_R_OUT + 1, 0, TILT_Z, PIN_HOLE))         # pin hole
    return y


# ---- 3. tilt head -----------------------------------------------------------
def make_head():
    """Two side plates, a webcam platform across their tops, and a split clamp for
    the 12 mm laser under the platform. Coordinates: tilt axis at the origin.
    Print upside down (webcam platform on the bed): no supports."""
    X = HEAD_X
    top = CHEEK_H / 2
    h = box(-X, -X + CHEEK_T, -22, 22, -top, top)
    h = h.union(box(X - CHEEK_T, X, -22, 22, -top, top))
    h = h.union(box(-X + 0.01, X - 0.01, -22, 22, top - PLAT_T, top))
    # laser clamp under the platform
    od = LASER_D + 8
    lz = LASER_Z
    y0, y1 = CLAMP_Y0, CLAMP_Y1                  # clamp sits forward of the tilt axis, leaving
    yc = (y0 + y1) / 2                           # a clear line along the axis for a screwdriver
    h = h.union(cyl_y(y0, y1, 0, lz, od))
    h = h.union(box(-6, 6, y0, y1, lz, top - PLAT_T + 0.01))
    lug_b = lz - od / 2 - 5
    h = h.union(box(-7.5, 7.5, y0, y1, lug_b, lz - od / 2 + 2))
    h = h.cut(cyl_y(y0 - 1, y1 + 1, 0, lz, LASER_D + 0.3))
    h = h.cut(box(-1, 1, y0 - 1, y1 + 1, lug_b - 1, lz))                              # split
    zs = lug_b + 2.6
    h = h.cut(cyl_x(-8, 8, yc - 6, zs, M3_HOLE)).cut(cyl_x(-8, 8, yc + 6, zs, M3_HOLE))  # pinch screws
    for yy in (yc - 6, yc + 6):
        h = h.cut(cq.Workplane("YZ").polygon(6, M3_NUT / math.cos(math.radians(30))).extrude(3)
                  .translate((4.6, yy, zs)))                                           # nut traps
    # strap slots for the webcam (velcro strap or zip ties)
    for sx in ((-1, 1) if CAMERA == "webcam" else ()):
        for sy in (-1, 1):
            h = h.cut(box(sx * 33 - 2, sx * 33 + 2, sy * 12 - 5, sy * 12 + 5, top - PLAT_T - 1, top + 1))
    # left plate: horn pocket outside, screw access; right plate: pin hole
    h = h.cut(horn_pocket_x(-X, 0, 0))
    h = h.cut(cyl_x(-X - 1, -X + CHEEK_T + 1, 0, 0, 5))
    # right plate: the pin is pressed into a through hole, which also lets a screwdriver
    # reach the tilt horn screw (through the yoke arm and this hole) before the pin goes in
    h = h.cut(cyl_x(X - CHEEK_T - 1, X + 1, 0, 0, PIN_PRESS))
    return h


# ---- 4. tilt pin ------------------------------------------------------------
PIN_LEN = (CHEEK_T - 0.8) + (ARM_R_IN - HEAD_X) + ARM_R_T - 0.3


def make_pin():
    """6 mm pin with a cap. Flat on one side so it prints lying down (strong)."""
    p = cyl_x(0, PIN_LEN, 0, 0, PIN_D).union(cyl_x(-2.5, 0.01, 0, 0, 11))
    p = p.cut(box(-5, PIN_LEN + 1, -10, 10, -10, -PIN_D / 2 + 0.6))
    return p


PRINTED = {"base": make_base, "pan_yoke": make_yoke, "tilt_head": make_head, "tilt_pin": make_pin}


# ---- stand-ins for bought parts (for checking and pictures) ------------------
def servo_dummy():
    """Servo with the tab underside at z = 0, shaft on the Z axis, body toward +X."""
    x0, x1 = -SV_SHAFT_END, SV_L - SV_SHAFT_END
    xc = (x0 + x1) / 2
    s = box(x0, x1, -SV_W / 2, SV_W / 2, -SV_BELOW_TAB, SV_TAB_T + SV_ABOVE_TAB)
    s = s.union(box(xc - SV_TAB_SPAN / 2, xc + SV_TAB_SPAN / 2, -SV_W / 2, SV_W / 2, 0, SV_TAB_T))
    s = s.union(cyl_z(0, 0, SV_TAB_T + SV_ABOVE_TAB - 0.01, SV_TAB_T + HORN_ABOVE_TAB - 2, 5))
    return s


def horn_dummy():
    """Horn on the servo above, same frame (tab underside at z = 0)."""
    zt = HORN_ABOVE_TAB + SV_TAB_T
    hb = cyl_z(0, 0, zt - 4, zt, 7)
    return hb.union(box(-HORN_LEN / 2 + 1, HORN_LEN / 2 - 1, -2.8, 2.8, zt - 1.8, zt))


def _to_tilt(shape):
    """Servo frame -> tilt frame: tab top face on x = 0, shaft along +X, body toward -Y."""
    return (shape.translate((0, 0, -SV_TAB_T))
            .rotate((0, 0, 0), (0, 1, 0), 90)
            .rotate((0, 0, 0), (1, 0, 0), -90))


def assembly(tilt_deg=0, pan_deg=0):
    """List of (name, shape, colour) for checks and pictures."""
    pan_servo = servo_dummy().translate((0, 0, TAB_Z - SV_TAB_T))
    pan_horn = horn_dummy().translate((0, 0, TAB_Z - SV_TAB_T))
    tilt_servo = _to_tilt(servo_dummy()).translate((ARM_L_OUT, 0, TILT_Z))
    tilt_horn = _to_tilt(horn_dummy()).translate((ARM_L_OUT, 0, 0))      # head frame
    laser = cyl_y(CLAMP_Y0 - 1, CLAMP_Y0 - 1 + LASER_L, 0, LASER_Z, LASER_D)
    cam = box(-36, 36, -14, 14, CHEEK_H / 2, CHEEK_H / 2 + 30)
    head_bits = [("tilt head", make_head(), "#d9822b"), ("laser", laser, "#c9a227"), ("tilt horn", tilt_horn, "#f2f2f2")]
    if CAMERA == "webcam":
        head_bits.append(("webcam", cam, "#3a3f47"))
    pin = make_pin().rotate((0, 0, 0), (0, 0, 1), 180).translate((ARM_R_OUT, 0, TILT_Z))
    out = [("base", make_base(), "#d9822b"), ("pan servo", pan_servo, "#2f6db3")]
    moving = [("pan horn", pan_horn, "#f2f2f2"), ("pan yoke", make_yoke(), "#e8a04f"), ("tilt servo", tilt_servo, "#2f6db3"), ("tilt pin", pin, "#e8a04f")]
    for n, s, c in head_bits:
        moving.append((n, s.rotate((0, 0, 0), (1, 0, 0), tilt_deg).translate((0, 0, TILT_Z)), c))
    moving = [(n, s.rotate((0, 0, 0), (0, 0, 1), pan_deg), c) for n, s, c in moving]
    return out + moving


# ---- print orientation ------------------------------------------------------
def for_printing(name):
    s = PRINTED[name]()
    if name == "base":                       # top face on the bed
        s = s.rotate((0, 0, 0), (1, 0, 0), 180)
    elif name == "tilt_head":                # webcam platform on the bed
        s = s.rotate((0, 0, 0), (1, 0, 0), 180)
    elif name == "tilt_pin":                 # flat side on the bed
        pass
    bb = s.val().BoundingBox()
    return s.translate((-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name in PRINTED:
        s = for_printing(name)
        cq.exporters.export(s, os.path.join(OUT, f"{name}.stl"), tolerance=0.05, angularTolerance=0.1)
        bb = s.val().BoundingBox()
        print(f"{name:10s} {bb.xlen:6.1f} x {bb.ylen:6.1f} x {bb.zlen:6.1f} mm  vol {s.val().Volume() / 1000:5.1f} cm3")
    print(f"tilt axis {TILT_Z:.1f} mm above base top plane z=0; base top at {PLATE_TOP}")
