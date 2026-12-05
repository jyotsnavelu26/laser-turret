"""
Laser turret with the webcam riding on it: 3D-printable parts (CadQuery).

Moves 180 degrees left-right (pan) and 180 degrees up-down (tilt: straight
down to straight up). The webcam and the laser tilt together, so the code
only has to keep the balloon in the middle of the picture.

Bought / owned parts it is built around:
  - 2 x MG90S micro servo, 180 degree type (22.8 x 12.2 mm body, tabs 32.2 mm,
    holes 27.8 mm apart) and the plastic horn that comes with each
  - NexiGo webcam, measured 123 W x 92 D x 60 H mm on its clip, held by its own
    1/4"-20 tripod thread
  - 12 mm x 45 mm focusable laser module (650 nm, 250 mW, 3-5 V, eBay 234443630480);
    any 12 mm tube from 34 to 45 mm long fits the clamp (the bore is open at both ends)
  - M3 screws, 12-16 mm long, for the laser clamp (they cut their own thread)

Run:  python webcam_turret_cad.py
      -> stl/*.stl and step/*.step (print orientation), turret_assembly.step
Every size is a parameter below. Measure your parts; if one differs, change the
number and run again. Sizes in mm.

Coordinates (assembly): pan axis = Z axis, the turret looks along +Y with both
servos centred (90), tilt axis is parallel to X. Base top surface at z = PLATE_TOP.
"""

import math
import os

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))

# ---- bought parts -----------------------------------------------------------
SV_L, SV_W = 22.8, 12.2        # servo body length, width
SV_TAB_SPAN = 32.2             # tab tip to tab tip
SV_HOLE_SPAN = 27.8            # tab hole spacing
SV_TAB_T = 2.5                 # tab thickness
SV_BELOW_TAB = 15.9            # servo bottom to underside of tabs
SV_ABOVE_TAB = 4.3             # top of tabs to top of case
SV_SHAFT_END = 6.1             # shaft centre to the near end of the body
HORN_ABOVE_TAB = 9.9           # top of tabs to top face of the horn arms (horn pushed on)
HORN_LEN, HORN_W = 36.0, 6.6   # pocket for the horn arms (double-arm and cross horns)
HORN_HUB = 8.0
HORN_DEPTH = 2.2               # how deep the horn sits in the printed part

LASER_D, LASER_L = 12.0, 45.0   # 12 mm x 45 mm, 250 mW 650 nm module

CAM_W = 123.0                  # webcam width (measured: 4.86 in)
CAM_DEPTH = 92.0               # front to back including the clip (measured: 3.62 in)
CAM_TOTAL_H = 60.0             # standing on its clip (measured: 2.36 in)
CAM_D, CAM_H = 35.0, 32.0      # camera body depth and height (stand-in for checks)
CAM_STAND = CAM_TOTAL_H - CAM_H   # clip foot bottom to underside of the camera body
TRIPOD_PROTRUDE = 4.5          # how far the 1/4" stud sticks up into the tripod hole

# ---- printing fits ----------------------------------------------------------
CLR = 0.3                      # clearance around servo bodies
M2_PILOT = 1.6                 # servo's own small screws bite into this
M3_CLEAR, M3_PILOT = 3.4, 2.6  # M3 screw passes through / cuts its own thread
PIN_D = 6.0                    # printed tilt pin
PIN_HOLE = 6.4                 # hole the pin turns in (yoke arm)
PIN_PRESS = 5.8                # hole the pin is pressed into (head)
KEY_HOLE = 12.3                # 12 mm key switch
SLOT_W = 6.8                   # slot for the 1/4"-20 thumbscrew

# 1/4"-20 UNC thread, printed (slightly undersized so a printed thread starts easily)
THREAD_MAJOR = 6.15
THREAD_PITCH = 25.4 / 20
THREAD_DEPTH = 0.62

# ---- base / pan -------------------------------------------------------------
TAB_Z = 2.5                    # underside of the block the pan servo tabs screw up into
PLATE_T = 3.0
PLATE_TOP = 8.4                # base top surface (1.8 mm below the yoke)
BASE = 110.0
BASE_WALL = 3.0
BASE_BOT = -25.0
DISC_BOT = TAB_Z + HORN_ABOVE_TAB - HORN_DEPTH    # yoke disc underside (1.8 above base top)
DISC_T = 4.0
DISC_D = 64.0
BEAM_TOP = DISC_BOT + 8.0     # the beam sits on the bed too (no overhang), 8 mm thick

# ---- head (tilt frame: tilt axis = X axis through the origin) ---------------
CHEEK_IN = CAM_W / 2 + 4.5     # cheek inner faces: 4.5 mm of room each side of the webcam
CHEEK_T = 5.0
HEAD_X = CHEEK_IN + CHEEK_T    # head outer faces at +-HEAD_X
CHEEK_Y = 22.0                 # cheeks span y = -22..22 (flush with the platform's back edge)
CHEEK_TOP = 21.0
PLAT_TOP = -14.0               # webcam platform top (webcam foot sits here)
PLAT_T = 6.0
PLAT_Y = 22.0                  # platform spans y = -22..22
SLOT_Y = 10.0                  # thumbscrew slot runs y = -10..10 (slide camera to balance)
LASER_X = -27.0                # laser runs along Y here, beside the thumbscrew
LASER_Z = PLAT_TOP - PLAT_T - LASER_D / 2 - 4 + 1   # tube top merges 1 mm into the platform
CLAMP_Y0, CLAMP_Y1 = -22.0, 20.0   # tube runs from the back edge (so the head prints standing on it)
LASER_Y0 = -17.0               # laser back end (wires come out the open back of the tube);
                               # the knurled focus cap sticks out 8 mm past the clamp front
LASER_SCREW_Y = (0.0, 14.0)    # two M3 screws press the laser up from below
LASER_PAD = 4.0                # extra plastic under the tube for those screws to bite
KNOB_D, KNOB_H = 22.0, 7.0

# How far below the tilt axis the head can reach while tilting +-90, including the
# heads of the laser screws (checked by check.py)
HEAD_REACH = 51.0
TILT_Z = BEAM_TOP + HEAD_REACH + 6.0     # tilt axis height (assembly frame)

# ---- yoke arms --------------------------------------------------------------
ARM_L_T, ARM_R_T = 4.0, 6.0
ARM_L_OUT = -(HEAD_X + HORN_ABOVE_TAB - HORN_DEPTH)   # tilt servo tabs bear on this face
ARM_L_IN = ARM_L_OUT + ARM_L_T
ARM_R_IN = HEAD_X + 1.5
ARM_R_OUT = ARM_R_IN + ARM_R_T
ARM_Y0, ARM_Y1 = -25.0, 14.0
ARM_TOP = TILT_Z + SV_W / 2 + 6.0
GUSSET = 8.0                   # brace length outside each arm (keeps the yoke under 175 mm long)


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


def tear_x(x0, x1, y, z, d, up=True):
    """Hole along X with a pointed top (or bottom), so it prints without support."""
    r = d / 2
    c = r * math.cos(math.radians(45))
    s = 1 if up else -1
    body = cq.Workplane("YZ").circle(r).extrude(x1 - x0)
    tip = cq.Workplane("YZ").polyline([(-c, s * c), (0, s * r * math.sqrt(2)), (c, s * c)]).close().extrude(x1 - x0)
    return body.union(tip).translate((x0, y, z))


def tear_x_fwd(x0, x1, y, z, d):
    """Hole along X with a point toward +Y (the 'up' side when the head is printed)."""
    r = d / 2
    c = r * math.cos(math.radians(45))
    body = cq.Workplane("YZ").circle(r).extrude(x1 - x0)
    tip = cq.Workplane("YZ").polyline([(c, -c), (r * math.sqrt(2), 0), (c, c)]).close().extrude(x1 - x0)
    return body.union(tip).translate((x0, y, z))


def tear_y(y0, y1, x, z, d, up=True):
    """Hole along Y with a pointed top (or bottom)."""
    r = d / 2
    c = r * math.cos(math.radians(45))
    s = 1 if up else -1
    body = cq.Workplane("XZ").circle(r).extrude(-(y1 - y0))
    tip = cq.Workplane("XZ").polyline([(-c, s * c), (0, s * r * math.sqrt(2)), (c, s * c)]).close().extrude(-(y1 - y0))
    return body.union(tip).translate((x, y0, z))


def horn_pocket_z(z_face):
    """Cross-shaped pocket going up into a face normal to Z."""
    z0, z1 = z_face - 0.1, z_face + HORN_DEPTH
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
    tabs screwed up into two blocks under the top plate. Key switch in the
    right wall. Print upside down (top face on the bed): no supports."""
    h = BASE / 2
    b = box(-h, h, -h, h, BASE_BOT, PLATE_TOP)
    b = b.edges("|Z").fillet(6)
    b = b.cut(box(-h + BASE_WALL, h - BASE_WALL, -h + BASE_WALL, h - BASE_WALL, BASE_BOT - 1, PLATE_TOP - PLATE_T))
    x0, x1 = -SV_SHAFT_END, SV_L - SV_SHAFT_END               # servo body, shaft at the origin
    xc = (x0 + x1) / 2
    for s in (-1, 1):                                           # blocks for the tabs
        xa = xc + s * (SV_L / 2 + CLR)
        xb = xc + s * (SV_TAB_SPAN / 2 + 2.5)
        blk = box(min(xa, xb), max(xa, xb), -SV_W / 2 - 1.5, SV_W / 2 + 1.5, TAB_Z, PLATE_TOP - PLATE_T + 0.01)
        b = b.union(blk)
        b = b.cut(cyl_z(xc + s * SV_HOLE_SPAN / 2, 0, TAB_Z - 1, PLATE_TOP - 1.0, M2_PILOT))
    b = b.cut(box(x0 - CLR, x1 + CLR, -SV_W / 2 - CLR, SV_W / 2 + CLR, TAB_Z - 1, PLATE_TOP + 1))   # body
    b = b.cut(cyl_z(0, 0, PLATE_TOP - PLATE_T - 1, PLATE_TOP + 1, 12))                               # horn hub
    b = b.cut(box(-9, 9, -h - 1, -h + BASE_WALL + 1, BASE_BOT - 1, BASE_BOT + 12))                  # cable slot (back)
    zk = (BASE_BOT + PLATE_TOP - PLATE_T) / 2
    b = b.cut(cq.Workplane("YZ").circle(KEY_HOLE / 2).extrude(BASE_WALL + 2)
              .translate((h - BASE_WALL - 1, -25, zk)))                                              # key switch
    for sx in (-1, 1):                                          # corner holes: screw or clamp it down
        for sy in (-1, 1):
            cx, cy = sx * (h - 8), sy * (h - 8)
            b = b.union(cyl_z(cx, cy, BASE_BOT, PLATE_TOP - PLATE_T + 0.01, 11))   # overlaps the walls
            b = b.cut(cyl_z(cx, cy, BASE_BOT - 1, PLATE_TOP + 1, 3.6))
    return b


# ---- 2. pan yoke ------------------------------------------------------------
def make_yoke():
    """Disc on the pan servo horn, a beam across, two tall arms. Tilt servo screws
    to the outside of the left arm; the printed pin turns in the right arm.
    Print as it stands (disc on the bed)."""
    y = cyl_z(0, 0, DISC_BOT, DISC_BOT + DISC_T, DISC_D)
    z1 = DISC_BOT + DISC_T
    y = y.union(box(ARM_L_OUT - GUSSET, ARM_R_OUT + GUSSET, ARM_Y0, ARM_Y1, DISC_BOT, BEAM_TOP))
    y = y.union(box(ARM_L_OUT, ARM_L_IN, ARM_Y0, ARM_Y1, z1, ARM_TOP))
    y = y.union(box(ARM_R_IN, ARM_R_OUT, ARM_Y0, ARM_Y1, z1, ARM_TOP))
    for xa, xb in ((ARM_L_OUT, ARM_L_IN), (ARM_R_IN, ARM_R_OUT)):        # gussets (outside the arms)
        for yy in (ARM_Y0, ARM_Y1 - 4):
            g = cq.Workplane("XZ").polyline([(0, 0), (GUSSET, 0), (0, 24)]).close().extrude(-4)
            g = g.mirror("YZ").translate((xa, yy, BEAM_TOP)) if xa < 0 else g.translate((xb, yy, BEAM_TOP))
            y = y.union(g)
    y = y.cut(horn_pocket_z(DISC_BOT))
    y = y.cut(cyl_z(0, 0, DISC_BOT - 1, BEAM_TOP + 1, 5))                       # horn screw access
    # tilt servo window in the left arm: body long axis along Y, body toward -Y
    wy0, wy1 = -(SV_L - SV_SHAFT_END) - CLR, SV_SHAFT_END + CLR
    y = y.cut(box(ARM_L_OUT - 1, ARM_L_IN + 1, wy0, wy1, TILT_Z - SV_W / 2 - CLR, TILT_Z + SV_W / 2 + CLR))
    yc = (-(SV_L - SV_SHAFT_END) + SV_SHAFT_END) / 2
    for s in (-1, 1):
        y = y.cut(cyl_x(ARM_L_OUT - 1, ARM_L_IN + 1, yc + s * SV_HOLE_SPAN / 2, TILT_Z, M2_PILOT))
    y = y.cut(tear_x(ARM_R_IN - 1, ARM_R_OUT + 1, 0, TILT_Z, PIN_HOLE))         # pin hole
    for yy in (ARM_Y0 + 6, ARM_Y1 - 6):                                         # zip-tie holes for cables
        y = y.cut(cyl_z(ARM_L_OUT - 7, yy, DISC_BOT - 1, BEAM_TOP + 1, 4))
    return y


# ---- 3. tilt head -----------------------------------------------------------
def make_head():
    """Two side cheeks, a webcam platform between them with a slot for the
    tripod thumbscrew, and a clamp for the 12 mm laser under the platform.
    Tilt frame: tilt axis on X through the origin.
    Print standing on its back edge (y = -22 face on the bed): every wall is
    then vertical and the laser bore points straight up. No supports."""
    X = HEAD_X
    h = box(-X, -CHEEK_IN, -CHEEK_Y, CHEEK_Y, PLAT_TOP - PLAT_T, CHEEK_TOP)
    h = h.union(box(CHEEK_IN, X, -CHEEK_Y, CHEEK_Y, PLAT_TOP - PLAT_T, CHEEK_TOP))
    h = h.union(box(-X + 0.01, X - 0.01, -PLAT_Y, PLAT_Y, PLAT_TOP - PLAT_T, PLAT_TOP))
    # thumbscrew slot (camera slides fore/aft to balance the head)
    h = h.cut(box(-SLOT_W / 2, SLOT_W / 2, -SLOT_Y, SLOT_Y, PLAT_TOP - PLAT_T - 1, PLAT_TOP + 1))
    h = h.cut(cyl_z(0, -SLOT_Y, PLAT_TOP - PLAT_T - 1, PLAT_TOP + 1, SLOT_W))
    h = h.cut(cyl_z(0, SLOT_Y, PLAT_TOP - PLAT_T - 1, PLAT_TOP + 1, SLOT_W))
    # laser holder: a tube hanging under the platform. Two M3 screws come up from
    # below, cut their own thread in the plastic and press the laser up into the
    # round top of the bore, so it sits straight and can't slide or turn.
    od = LASER_D + 8
    lz, lx = LASER_Z, LASER_X
    y0, y1 = CLAMP_Y0, CLAMP_Y1
    h = h.union(cyl_y(y0, y1, lx, lz, od))
    h = h.union(box(lx - od / 2, lx + od / 2, y0, y1, lz, PLAT_TOP - PLAT_T + 0.01))   # web up to the platform
    for yy in LASER_SCREW_Y:
        h = h.union(cyl_z(lx, yy, lz - od / 2 - LASER_PAD, lz - od / 2 + 2, 9))      # screw bosses
        h = h.cut(cyl_z(lx, yy, lz - od / 2 - LASER_PAD - 1, lz, M3_PILOT))
    h = h.cut(cyl_y(y0 - 1, y1 + 1, lx, lz, LASER_D + 0.3))                     # bore (vertical when printed)
    # left cheek: horn pocket outside + screwdriver hole; right cheek: pin hole (through,
    # so a screwdriver reaches the tilt horn screw before the pin goes in)
    h = h.cut(horn_pocket_x(-X, 0, 0))
    h = h.cut(cyl_x(-X - 1, -CHEEK_IN + 1, 0, 0, 5))
    h = h.cut(tear_x_fwd(CHEEK_IN - 1, X + 1, 0, 0, PIN_PRESS))
    # soften the cheek corners
    return h


# ---- 4. tilt pin ------------------------------------------------------------
PIN_LEN = (CHEEK_T - 0.8) + (ARM_R_IN - HEAD_X) + ARM_R_T - 0.3


def make_pin():
    """6 mm pin with a cap. Flat on one side so it prints lying down (strong)."""
    p = cyl_x(0, PIN_LEN, 0, 0, PIN_D).union(cyl_x(-2.5, 0.01, 0, 0, 11))
    p = p.cut(box(-5, PIN_LEN + 1, -10, 10, -10, -PIN_D / 2 + 0.6))
    return p


# ---- 5. tripod thumbscrew ---------------------------------------------------
STUD_LEN = PLAT_T + TRIPOD_PROTRUDE


def make_thumbscrew():
    """1/4"-20 thumbscrew: knob under the platform, thread up into the webcam's
    tripod hole. Print knob-down, thread straight up, 0.12-0.16 mm layers."""
    knob = cyl_z(0, 0, 0, KNOB_H, KNOB_D)
    for i in range(8):                                            # finger grips
        a = 2 * math.pi * i / 8
        knob = knob.cut(cyl_z((KNOB_D / 2 + 1.2) * math.cos(a), (KNOB_D / 2 + 1.2) * math.sin(a), -1, KNOB_H + 1, 4.4))
    knob = knob.faces(">Z").edges().chamfer(0.6)
    r_root = THREAD_MAJOR / 2 - THREAD_DEPTH
    z0 = KNOB_H - 0.01
    core = cyl_z(0, 0, z0, z0 + STUD_LEN, 2 * r_root + 0.02)
    # thread: a 60 degree profile swept along a helix
    p = THREAD_PITCH
    flat = p / 8
    half_base = THREAD_DEPTH * math.tan(math.radians(30)) + flat / 2
    prof = (cq.Workplane("XZ").polyline([(r_root - 0.05, -half_base), (THREAD_MAJOR / 2, -flat / 2),
                                         (THREAD_MAJOR / 2, flat / 2), (r_root - 0.05, half_base)]).close())
    turns_h = STUD_LEN - 1.0
    helix = cq.Wire.makeHelix(p, turns_h, r_root)
    thread = prof.sweep(cq.Workplane("XY").add(helix), isFrenet=True)
    thread = thread.translate((0, 0, z0 + 0.3))
    stud = core.union(thread)
    stud = stud.intersect(cyl_z(0, 0, z0, z0 + STUD_LEN, THREAD_MAJOR + 1)
                          .cut(cq.Workplane("XY").circle(THREAD_MAJOR).circle(THREAD_MAJOR / 2 - 0.45)
                               .extrude(0.6).translate((0, 0, z0 + STUD_LEN - 0.6))))
    s = knob.union(stud)
    return s


PRINTED = {"base": make_base, "pan_yoke": make_yoke, "tilt_head": make_head,
           "tilt_pin": make_pin, "tripod_thumbscrew": make_thumbscrew}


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
    zt = HORN_ABOVE_TAB + SV_TAB_T
    hb = cyl_z(0, 0, zt - 4, zt, 7)
    return hb.union(box(-HORN_LEN / 2 + 1, HORN_LEN / 2 - 1, -2.8, 2.8, zt - 1.8, zt))


def webcam_dummy():
    """NexiGo-style webcam on its folded clip (tilt frame), sitting on the platform."""
    foot = box(-20, 20, -CAM_DEPTH / 2, CAM_DEPTH / 2, PLAT_TOP, PLAT_TOP + 6)     # clip, 92 mm front to back
    stem = box(-20, 20, -10, 0, PLAT_TOP + 6, PLAT_TOP + CAM_STAND)
    body = box(-CAM_W / 2, CAM_W / 2, -CAM_D / 2, CAM_D / 2, PLAT_TOP + CAM_STAND, PLAT_TOP + CAM_TOTAL_H)
    return foot.union(stem).union(body)


def _to_tilt(shape):
    """Servo frame -> tilt frame: tab top face on x = 0, shaft along +X, body toward -Y."""
    return (shape.translate((0, 0, -SV_TAB_T))
            .rotate((0, 0, 0), (0, 1, 0), 90)
            .rotate((0, 0, 0), (1, 0, 0), -90))


def head_group():
    """Parts that tilt, in the tilt frame (axis on X through the origin)."""
    laser = cyl_y(LASER_Y0, LASER_Y0 + LASER_L, LASER_X, LASER_Z, LASER_D)
    tilt_horn = _to_tilt(horn_dummy()).translate((ARM_L_OUT, 0, 0))
    screw = make_thumbscrew().translate((0, 0, PLAT_TOP - PLAT_T - KNOB_H))
    # M3 x 10 laser screws, worst case: touching the laser with 2 mm still showing
    zb = LASER_Z - (LASER_D + 8) / 2 - LASER_PAD - 2
    m3 = None
    for yy in LASER_SCREW_Y:
        s = cyl_z(LASER_X, yy, zb - 3, zb, 5.5).union(cyl_z(LASER_X, yy, zb, LASER_Z - LASER_D / 2, 2.9))
        m3 = s if m3 is None else m3.union(s)
    return [("tilt head", make_head(), "#d9822b"), ("laser", laser, "#c9a227"),
            ("tilt horn", tilt_horn, "#f2f2f2"), ("thumbscrew", screw, "#e8a04f"),
            ("webcam", webcam_dummy(), "#3a3f47"), ("laser screws", m3, "#9a9a9a")]


def assembly(tilt_deg=0, pan_deg=0):
    """List of (name, shape, colour) in the assembly frame. tilt +90 = straight up,
    -90 = straight down; pan +-90 = full left / right."""
    pan_servo = servo_dummy().translate((0, 0, TAB_Z - SV_TAB_T))
    pan_horn = horn_dummy().translate((0, 0, TAB_Z - SV_TAB_T))
    tilt_servo = _to_tilt(servo_dummy()).translate((ARM_L_OUT, 0, TILT_Z))
    pin = make_pin().rotate((0, 0, 0), (0, 0, 1), 180).translate((ARM_R_OUT, 0, TILT_Z))
    fixed = [("base", make_base(), "#d9822b"), ("pan servo", pan_servo, "#2f6db3")]
    moving = [("pan horn", pan_horn, "#f2f2f2"), ("pan yoke", make_yoke(), "#e8a04f"),
              ("tilt servo", tilt_servo, "#2f6db3"), ("tilt pin", pin, "#e8a04f")]
    for n, s, c in head_group():
        moving.append((n, s.rotate((0, 0, 0), (1, 0, 0), tilt_deg).translate((0, 0, TILT_Z)), c))
    moving = [(n, s.rotate((0, 0, 0), (0, 0, 1), pan_deg), c) for n, s, c in moving]
    return fixed + moving


# ---- print orientation ------------------------------------------------------
def for_printing(name):
    s = PRINTED[name]()
    if name == "base":                         # top face on the bed
        s = s.rotate((0, 0, 0), (1, 0, 0), 180)
    elif name == "tilt_head":                  # back edge on the bed (+Y becomes up)
        s = s.rotate((0, 0, 0), (1, 0, 0), 90)
    bb = s.val().BoundingBox()
    return s.translate((-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))


def export_all():
    os.makedirs(os.path.join(HERE, "stl"), exist_ok=True)
    os.makedirs(os.path.join(HERE, "step"), exist_ok=True)
    sizes = {}
    for name in PRINTED:
        s = for_printing(name)
        cq.exporters.export(s, os.path.join(HERE, "stl", f"{name}.stl"), tolerance=0.02, angularTolerance=0.1)
        cq.exporters.export(s, os.path.join(HERE, "step", f"{name}.step"))
        bb = s.val().BoundingBox()
        sizes[name] = (bb.xlen, bb.ylen, bb.zlen, s.val().Volume() / 1000)
        print(f"{name:18s} {bb.xlen:6.1f} x {bb.ylen:6.1f} x {bb.zlen:6.1f} mm  vol {s.val().Volume() / 1000:5.1f} cm3")
    # whole turret, parts in place, for Fusion 360 / SolidWorks
    asm = cq.Assembly(name="laser_turret")
    for n, s, c in assembly(0, 0):
        asm.add(s, name=n.replace(" ", "_"), color=cq.Color(c))
    asm.save(os.path.join(HERE, "turret_assembly.step"))
    print(f"tilt axis {TILT_Z:.1f} mm above z=0 (base top at {PLATE_TOP}); "
          f"turret height {ARM_TOP - BASE_BOT:.1f} mm")
    return sizes


if __name__ == "__main__":
    export_all()
