"""
Laser turret: 3D-printable parts (CadQuery).

Two NEMA 17 steppers (pan + tilt), a USB webcam and a 33 x 33 mm laser module.
Run:  python turret_cad.py            -> writes stl/*.stl and turret_assembly.step
Every size is a parameter below; change one and run again.

Coordinates (assembly): base top surface is z = 0, pan axis is the Z axis,
the turret looks along +Y. All sizes in mm.
"""

import math
import os

import cadquery as cq

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stl")

# ---- bought parts -----------------------------------------------------------
NEMA = 42.3            # motor face, square
NEMA_LEN = 38          # motor body length (17HE15-1504S); 40 mm motors also fit
NEMA_HOLE = 31.0       # mounting hole spacing
NEMA_BOSS = 22.0       # centre boss diameter
SHAFT = 5.0            # shaft diameter
SHAFT_LEN = 24         # shaft sticking out of the motor face
BEARING_OD, BEARING_W = 22.0, 7.0    # 608 skate bearing
LASER_W = 33.0         # laser module body, square
LASER_L = 50.0         # laser module body length
CAM_W = 78             # space between the head's side walls, for the webcam

# ---- printing fits ----------------------------------------------------------
CLR = 0.3              # general clearance
M3_HOLE = 3.4          # M3 clearance hole
M3_TAP = 2.8           # M3 screw cuts its own thread in plastic
M3_NUT = 5.8           # M3 nut across flats, with clearance
M8_TAP = 7.0           # M8 bolt cuts its own thread in the left arm

# ---- layout -----------------------------------------------------------------
HUB_GAP = 3            # gap between base top and pan hub
TILT_Z = 75            # tilt axis above the yoke plate top
YOKE_T = 6             # yoke plate thickness
YOKE_D = 56            # yoke depth (front to back)
ARM_L_T, ARM_R_T = 8, 6
HEAD_D = 50            # head depth
CHEEK_L, CHEEK_R = 8, 6
PLAT_T = 5             # camera platform thickness
PLAT_Z = -22           # camera platform top, relative to the tilt axis
AXLE_GAP = 3           # left: gap between arm and head (M8 bolt threads into the arm)
HUB_GAP_R = 2          # right: gap between the arm and the tilt hub
HUB_FLANGE_D, HUB_FLANGE_T = 34, 4
HUB_BOSS_D, HUB_BOSS_L = 18, 12
HUB_PCD = 26

# x positions (head-centred, yoke frame)
CL_IN = -CAM_W / 2                 # left cheek inner face
CL_OUT = CL_IN - CHEEK_L
CR_IN = CAM_W / 2
CR_OUT = CR_IN + CHEEK_R
ARM_L_IN = CL_OUT - AXLE_GAP
ARM_L_OUT = ARM_L_IN - ARM_L_T
ARM_R_IN = CR_OUT + HUB_FLANGE_T + HUB_BOSS_L + HUB_GAP_R
ARM_R_OUT = ARM_R_IN + ARM_R_T
PAN_X = 37                         # pan axis position in the yoke frame (balances the tilt motor)

BASE_IN = NEMA + 2.2               # base inside width
BASE_WALL = 5
BASE_TOP_T = 6
BASE_H = NEMA_LEN + 8              # inside height under the top plate
FOOT = 120
FOOT_T = 5


# ---- helpers ----------------------------------------------------------------
def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0).translate(
        ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def cyl_z(x, y, z0, z1, d):
    return cq.Workplane("XY").circle(d / 2).extrude(z1 - z0).translate((x, y, z0))


def cyl_x(x0, x1, y, z, d):
    return cq.Workplane("YZ").circle(d / 2).extrude(x1 - x0).translate((x0, y, z))


def tear_x(x0, x1, y, z, d):
    """Hole along X shaped like a teardrop (point up), so it prints without support."""
    r = d / 2
    c = r * math.cos(math.radians(45))
    body = cq.Workplane("YZ").circle(r).extrude(x1 - x0)
    tip = cq.Workplane("YZ").polyline([(-c, c), (0, r * math.sqrt(2)), (c, c)]).close().extrude(x1 - x0)
    return body.union(tip).translate((x0, y, z))


def hex_z(x, y, z0, depth, flats=M3_NUT):
    return cq.Workplane("XY").polygon(6, flats / math.cos(math.radians(30))).extrude(depth).translate((x, y, z0))


def hex_x(x0, depth, y, z, flats=M3_NUT):
    return cq.Workplane("YZ").polygon(6, flats / math.cos(math.radians(30))).extrude(depth).translate((x0, y, z))


# ---- 1. base ----------------------------------------------------------------
def make_base():
    """Holds the pan motor shaft-up. Top surface at z = 0. Screw the foot to a board."""
    o = BASE_IN / 2 + BASE_WALL
    zb = -(BASE_TOP_T + BASE_H)
    b = box(-o, o, -o, o, zb, 0)
    b = b.cut(box(-BASE_IN / 2, BASE_IN / 2, -BASE_IN / 2, BASE_IN / 2, zb - 1, -BASE_TOP_T))
    b = b.union(box(-FOOT / 2, FOOT / 2, -FOOT / 2, FOOT / 2, zb, zb + FOOT_T))
    b = b.cut(box(-BASE_IN / 2, BASE_IN / 2, -BASE_IN / 2, BASE_IN / 2, zb - 1, zb + FOOT_T + 1))
    for sx, sy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:          # gussets
        if sx:
            g = cq.Workplane("XZ").polyline([(o, zb + FOOT_T), (FOOT / 2 - 4, zb + FOOT_T), (o, zb + FOOT_T + 30)]).close().extrude(2).translate((0, 2, 0))
            g = g.translate((0, 0, 0)) if sx > 0 else g.mirror("YZ")
            b = b.union(g.translate((0, 14, 0))).union(g.translate((0, -14, 0)))
        else:
            g = cq.Workplane("YZ").polyline([(o, zb + FOOT_T), (FOOT / 2 - 4, zb + FOOT_T), (o, zb + FOOT_T + 30)]).close().extrude(2).translate((-1, 0, 0))
            g = g if sy > 0 else g.mirror("XZ")
            b = b.union(g.translate((14, 0, 0))).union(g.translate((-14, 0, 0)))
    b = b.cut(cyl_z(0, 0, -BASE_TOP_T - 1, 1, NEMA_BOSS + 1))     # motor boss
    for sx in (-1, 1):
        for sy in (-1, 1):
            b = b.cut(cyl_z(sx * NEMA_HOLE / 2, sy * NEMA_HOLE / 2, -BASE_TOP_T - 1, 1, M3_HOLE))
            b = b.cut(cyl_z(sx * 50, sy * 50, zb - 1, zb + FOOT_T + 1, 4.5))   # wood screws
    b = b.cut(box(o - BASE_WALL - 1, o + 1, -12, 12, zb + FOOT_T, zb + FOOT_T + 24))  # cable window
    return b


# ---- 2. shaft hub (print 2) -------------------------------------------------
def make_hub():
    """Clamps onto a 5 mm motor shaft with an M3 set screw. Flange on the bed."""
    h = cyl_z(0, 0, 0, HUB_FLANGE_T, HUB_FLANGE_D).union(
        cyl_z(0, 0, HUB_FLANGE_T, HUB_FLANGE_T + HUB_BOSS_L, HUB_BOSS_D))
    h = h.cut(cyl_z(0, 0, -1, 50, SHAFT + 0.25))
    zs = HUB_FLANGE_T + HUB_BOSS_L / 2 + 1
    h = h.cut(cq.Workplane("YZ").circle(M3_HOLE / 2 - 0.1).extrude(20).translate((0, 0, zs)))        # set screw
    h = h.cut(box(3.9, 6.9, -M3_NUT / 2, M3_NUT / 2, zs - M3_NUT / 2 - 0.3, 99))               # nut slot from top
    for i in range(3):
        a = math.radians(90 + 120 * i)
        h = h.cut(cyl_z(HUB_PCD / 2 * math.cos(a), HUB_PCD / 2 * math.sin(a), -1, 50, M3_HOLE))
    return h


def hub_holes(wp, axis_pt, normal, nut_side_depth=3.0):
    """Not used directly; hub screw pattern is cut in place below."""
    return wp


# ---- 3. yoke ----------------------------------------------------------------
def make_yoke():
    """U-bracket on the pan hub. Plate bottom z = 0 (yoke frame), head centred at x = 0."""
    za = YOKE_T + TILT_Z
    r_top = YOKE_D / 2
    y = box(ARM_L_OUT, ARM_R_OUT, -YOKE_D / 2, YOKE_D / 2, 0, YOKE_T)
    for x0, x1 in [(ARM_L_OUT, ARM_L_IN), (ARM_R_IN, ARM_R_OUT)]:
        arm = box(x0, x1, -YOKE_D / 2, YOKE_D / 2, 0, za).union(cyl_x(x0, x1, 0, za, YOKE_D))
        y = y.union(arm)
    # gussets inside the arms, front and back edge
    for sy in (-1, 1):
        yy = sy * (YOKE_D / 2 - 2)
        gl = cq.Workplane("XZ").polyline([(ARM_L_IN, YOKE_T), (ARM_L_IN + 6, YOKE_T), (ARM_L_IN, YOKE_T + 30)]).close().extrude(2).translate((0, yy + 1, 0))
        gr = cq.Workplane("XZ").polyline([(ARM_R_IN, YOKE_T), (ARM_R_IN - 12, YOKE_T), (ARM_R_IN, YOKE_T + 30)]).close().extrude(2).translate((0, yy + 1, 0))
        y = y.union(gl).union(gr)
    # left arm: M8 axle bolt threads straight into the plastic
    y = y.cut(cyl_x(ARM_L_OUT - 1, ARM_L_IN + 1, 0, za, M8_TAP))
    # right arm: tilt motor boss + 4 screws
    y = y.cut(tear_x(ARM_R_IN - 1, ARM_R_OUT + 1, 0, za, NEMA_BOSS + 1))
    for sy in (-1, 1):
        for sz in (-1, 1):
            y = y.cut(cyl_x(ARM_R_IN - 1, ARM_R_OUT + 1, sy * NEMA_HOLE / 2, za + sz * NEMA_HOLE / 2, M3_HOLE))
    # pan hub: 3 screws from below, nuts in pockets on top
    for i in range(3):
        a = math.radians(90 + 120 * i)
        hx, hy = PAN_X + HUB_PCD / 2 * math.cos(a), HUB_PCD / 2 * math.sin(a)
        y = y.cut(cyl_z(hx, hy, -1, YOKE_T + 1, M3_HOLE))
        y = y.cut(hex_z(hx, hy, YOKE_T - 3, 4))
    # cable tie slots
    for x in (ARM_L_OUT + 2, ):
        pass
    for sy in (-1, 1):
        y = y.cut(box(-20, -10, sy * 16 - 2, sy * 16 + 2, -1, YOKE_T + 1))
    return y


# ---- 4. tilt head -----------------------------------------------------------
def make_head():
    """Camera platform with two side walls. Tilt axis at (0, 0, 0) in head frame."""
    zb = PLAT_Z - PLAT_T
    rr = 18
    h = box(CL_OUT, CR_OUT, -HEAD_D / 2, HEAD_D / 2, zb, PLAT_Z)
    for x0, x1 in [(CL_OUT, CL_IN), (CR_IN, CR_OUT)]:
        cheek = box(x0, x1, -HEAD_D / 2, HEAD_D / 2, zb, 0).union(cyl_x(x0, x1, 0, 0, 2 * rr))
        h = h.union(cheek)
    # back lip so the camera can be pushed against it
    h = h.union(box(CL_IN, CR_IN, -HEAD_D / 2, -HEAD_D / 2 + 3, PLAT_Z, PLAT_Z + 6))
    # left: 608 bearing pocket from outside, through hole for the bolt
    h = h.cut(tear_x(CL_OUT - 1, CL_OUT + BEARING_W, 0, 0, BEARING_OD + 0.15))
    h = h.cut(cyl_x(CL_OUT, CL_IN + 1, 0, 0, 16))
    # right: tilt hub flange screws, nuts on the inside in pockets
    h = h.cut(cyl_x(CR_IN - 1, CR_OUT + 1, 0, 0, 8))
    for i in range(3):
        a = math.radians(90 + 120 * i)
        hy, hz = HUB_PCD / 2 * math.cos(a), HUB_PCD / 2 * math.sin(a)
        h = h.cut(cyl_x(CR_IN - 1, CR_OUT + 1, hy, hz, M3_HOLE))
        h = h.cut(hex_x(CR_IN - 1, 4, hy, hz))
    # platform: 1/4"-20 tripod screw hole, cable notch, zip-tie slots
    h = h.cut(cyl_z(0, 0, zb - 1, PLAT_Z + 1, 6.8))
    h = h.cut(box(-8, 8, -HEAD_D / 2 - 1, -HEAD_D / 2 + 8, zb - 1, PLAT_Z + 7))
    for sx in (-1, 1):
        for sy in (-1, 1):
            h = h.cut(box(sx * 33 - 1.5, sx * 33 + 1.5, sy * 8 - 3, sy * 8 + 3, zb - 1, PLAT_Z + 1))
    # laser holder screws: 4 holes, nuts in pockets on the platform top
    for sx in (-1, 1):
        for sy in (-1, 1):
            hx, hy = sx * LASER_TAB_X, sy * LASER_TAB_Y
            h = h.cut(cyl_z(hx, hy, zb - 1, PLAT_Z + 1, M3_HOLE))
            h = h.cut(hex_z(hx, hy, PLAT_Z - 3.6, 4))      # nut sits low so an M3x8 ends flush
    return h


# ---- 5. laser holder --------------------------------------------------------
RING_L = 10
LW = LASER_W + 0.8                    # inside of the rings
RW = 3                                # ring wall
LASER_TAB_X = LW / 2 + RW + 4.5
LASER_TAB_Y = HEAD_D / 2 - RING_L / 2


def make_laser_holder():
    """Two square rings joined at the bottom. In head frame: top face touches the platform."""
    zt = PLAT_Z - PLAT_T
    zb = zt - (LW + 2 * RW)
    o = LW / 2 + RW
    hold = None
    for sy in (-1, 1):
        yc = sy * LASER_TAB_Y
        ring = box(-o, o, yc - RING_L / 2, yc + RING_L / 2, zb, zt).cut(
            box(-LW / 2, LW / 2, yc - RING_L, yc + RING_L, zb + RW, zt - RW))
        tabs = box(-LASER_TAB_X - 4.5, LASER_TAB_X + 4.5, yc - RING_L / 2, yc + RING_L / 2, zt - 4, zt)
        part = ring.union(tabs)
        for sx in (-1, 1):
            part = part.cut(cyl_z(sx * LASER_TAB_X, yc, zt - 5, zt + 1, M3_HOLE))
        # clamp screws: one from below, one from the side (self-tapping M3)
        part = part.union(cyl_z(0, yc, zb - 4, zb, 8)).cut(cyl_z(0, yc, zb - 5, zb + RW + 1, M3_TAP))
        part = part.union(cyl_x(o, o + 4, yc, (zb + zt) / 2, 8)).cut(cyl_x(o - RW - 1, o + 5, yc, (zb + zt) / 2, M3_TAP))
        hold = part if hold is None else hold.union(part)
    for sx in (-1, 1):                                    # bottom rails
        hold = hold.union(box(sx * o - RW if sx > 0 else -o, sx * o if sx > 0 else -o + RW,
                              -LASER_TAB_Y, LASER_TAB_Y, zb, zb + RW))
    hold = hold.union(box(-4, 4, -LASER_TAB_Y, LASER_TAB_Y, zb, zb + RW))
    return hold


# ---- dummies for the preview only ------------------------------------------
def nema_dummy():
    m = box(-NEMA / 2, NEMA / 2, -NEMA / 2, NEMA / 2, -NEMA_LEN, 0)
    m = m.edges("|Z").chamfer(4)
    m = m.union(cyl_z(0, 0, 0, 2, NEMA_BOSS)).union(cyl_z(0, 0, 0, SHAFT_LEN, SHAFT))
    return m


def assembly(tilt_deg=0.0, pan_deg=0.0):
    """Return list of (name, shape, colour) in assembly coordinates."""
    z_plate = HUB_GAP + HUB_BOSS_L + HUB_FLANGE_T
    za = z_plate + YOKE_T + TILT_Z
    parts = []
    parts.append(("base", make_base(), "#3a3f47"))
    parts.append(("pan motor", nema_dummy().translate((0, 0, -BASE_TOP_T)), "#9aa0a6"))
    pan_hub = make_hub().mirror("XY").translate((0, 0, z_plate))
    yoke_items = [("pan hub", pan_hub.translate((PAN_X, 0, 0)), "#d9822b")]
    yoke_items.append(("yoke", make_yoke().translate((0, 0, z_plate)), "#3a3f47"))
    tm = nema_dummy().rotate((0, 0, 0), (0, 1, 0), -90).translate((ARM_R_OUT, 0, za))
    yoke_items.append(("tilt motor", tm, "#9aa0a6"))
    yoke_items.append(("M8 bolt", cyl_x(ARM_L_OUT, ARM_L_OUT + 20, 0, za, 8).union(cyl_x(ARM_L_OUT - 5.3, ARM_L_OUT, 0, za, 14)), "#c0c0c0"))
    head_items = [("head", make_head(), "#d9822b"),
                  ("laser holder", make_laser_holder(), "#3a3f47"),
                  ("tilt hub", make_hub().rotate((0, 0, 0), (0, 1, 0), 90).translate((CR_OUT, 0, 0)), "#d9822b"),
                  ("bearing", cyl_x(CL_OUT, CL_OUT + BEARING_W, 0, 0, BEARING_OD), "#c0c0c0"),
                  ("webcam", box(-37, 37, -15, 15, PLAT_Z, PLAT_Z + 32).edges("|Y").fillet(6), "#202124"),
                  ("lens", cyl_z(0, 0, 0, 3, 14).rotate((0, 0, 0), (1, 0, 0), -90).translate((0, 15, PLAT_Z + 16)), "#5f6368"),
                  ("laser", box(-LASER_W / 2, LASER_W / 2, -LASER_TAB_Y - 5, LASER_TAB_Y + 5,
                                PLAT_Z - PLAT_T - RW - 0.4 - LASER_W, PLAT_Z - PLAT_T - RW - 0.4), "#b0b4b8")]
    for n, s, c in head_items:
        s = s.rotate((0, 0, 0), (1, 0, 0), tilt_deg).translate((0, 0, za))
        yoke_items.append((n, s, c))
    for n, s, c in yoke_items:
        s = s.translate((-PAN_X, 0, 0)).rotate((0, 0, 0), (0, 0, 1), pan_deg)
        parts.append((n, s, c))
    return parts


PRINTED = {
    "base": make_base,
    "hub_x2": make_hub,
    "yoke": make_yoke,
    "tilt_head": make_head,
    "laser_holder": make_laser_holder,
}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, fn in PRINTED.items():
        shape = fn()
        if name == "laser_holder":                # print upside down: tabs on the bed
            shape = shape.rotate((0, 0, 0), (1, 0, 0), 180)
        bb = shape.val().BoundingBox()
        shape = shape.translate((0, 0, -bb.zmin))
        cq.exporters.export(shape, os.path.join(OUT, f"{name}.stl"), tolerance=0.02, angularTolerance=0.1)
        bb = shape.val().BoundingBox()
        print(f"{name:14s} {bb.xlen:6.1f} x {bb.ylen:6.1f} x {bb.zlen:6.1f} mm   volume {shape.val().Volume() / 1000:6.1f} cm3")
    asm = cq.Assembly()
    for n, s, c in assembly():
        asm.add(s, name=n.replace(" ", "_"), color=cq.Color(c))
    asm.save(os.path.join(os.path.dirname(OUT), "turret_assembly.step"))
    print("assembly saved")
