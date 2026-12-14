"""Full movement check for the webcam turret (run after any CAD change).

1. Tilt sweep, -95..+95 degrees in 5 degree steps (a little past the servo's 180
   degrees in case a servo overshoots): smallest gap between every tilting part
   (head, webcam, laser, laser screws, thumbscrew, tilt horn) and every part that
   holds it (yoke, tilt servo, tilt pin).
2. Pan sweep, -90..+90 in 10 degree steps, at tilt -90, 0 and +90: smallest gap
   between everything that turns and everything that stays still (base, pan servo,
   key switch with its key in).
3. Servo load: mass and centre of gravity of the moving parts, the torque each servo
   has to hold, and how that compares with the MG90S rating.

Gaps are true solid-to-solid minimum distances (OpenCascade BRepExtrema).
"""
import math
import time

import cadquery as cq

import webcam_turret_cad as T

t0 = time.time()

# ---- stand-ins ---------------------------------------------------------------
def thumbscrew_simple():
    """Knob + stud as plain cylinders (same outside size as the real thumbscrew)."""
    z0 = T.PLAT_TOP - T.PLAT_T - T.KNOB_H
    knob = T.cyl_z(0, 0, z0, z0 + T.KNOB_H, T.KNOB_D)
    stud = T.cyl_z(0, 0, z0 + T.KNOB_H, z0 + T.KNOB_H + T.STUD_LEN, T.THREAD_MAJOR)
    return knob.union(stud)


def key_switch():
    """12 mm key switch in the base's right wall, key in and turned upright (worst case)."""
    h = T.BASE / 2
    zk = (T.BASE_BOT + T.PLATE_TOP - T.PLATE_T) / 2
    bezel = T.cyl_x(h, h + 3, -25, zk, 18)
    barrel = T.cyl_x(h + 3, h + 10, -25, zk, 12)
    key = T.box(h + 10, h + 32, -26.5, -23.5, zk - 9, zk + 13)        # key head, standing up
    return bezel.union(barrel).union(key)


head_parts = {n: s for n, s, _ in T.head_group()}
head_parts["thumbscrew"] = thumbscrew_simple()

tilt_servo = T._to_tilt(T.servo_dummy()).translate((T.ARM_L_OUT, 0, T.TILT_Z))
pin = T.make_pin().rotate((0, 0, 0), (0, 0, 1), 180).translate((T.ARM_R_OUT, 0, T.TILT_Z))
holders = {"pan yoke": T.make_yoke(), "tilt servo": tilt_servo, "tilt pin": pin}

# pairs that touch by design
TOUCH = {("tilt horn", "tilt servo"), ("tilt head", "tilt pin")}


def gap(a, b):
    return a.val().distance(b.val())


# ---- 1. tilt sweep -----------------------------------------------------------
print("1. TILT SWEEP (-95..+95 deg, 5 deg steps)")
worst = {}
for tilt in range(-95, 96, 5):
    for hn, hs in head_parts.items():
        moved = hs.rotate((0, 0, 0), (1, 0, 0), tilt).translate((0, 0, T.TILT_Z))
        for yn, ys in holders.items():
            if (hn, yn) in TOUCH:
                continue
            d = gap(moved, ys)
            if (hn, yn) not in worst or d < worst[(hn, yn)][0]:
                worst[(hn, yn)] = (d, tilt)
tilt_min = min(v[0] for v in worst.values())
for (hn, yn), (d, a) in sorted(worst.items(), key=lambda kv: kv[1][0])[:8]:
    print(f"   {hn:13s} <-> {yn:10s}: closest {d:5.1f} mm (at tilt {a:+d})")
print(f"   smallest gap anywhere in the tilt range: {tilt_min:.1f} mm   [{time.time() - t0:.0f} s]")

# ---- 2. pan sweep ------------------------------------------------------------
print("2. PAN SWEEP (-90..+90 deg, 10 deg steps, at tilt -90 / 0 / +90)")
fixed = {"base": T.make_base(), "key switch": key_switch(),
         "pan servo": T.servo_dummy().translate((0, 0, T.TAB_Z - T.SV_TAB_T))}
pan_worst = {}
for tilt in (-90, 0, 90):
    turning = {"pan yoke": holders["pan yoke"], "tilt servo": tilt_servo}
    for hn, hs in head_parts.items():
        turning[hn] = hs.rotate((0, 0, 0), (1, 0, 0), tilt).translate((0, 0, T.TILT_Z))
    for pan in range(-90, 91, 10):
        for mn, ms in turning.items():
            m2 = ms.rotate((0, 0, 0), (0, 0, 1), pan)
            for fn, fs in fixed.items():
                if (mn, fn) == ("pan yoke", "pan servo"):
                    continue      # joined through the horn
                d = gap(m2, fs)
                if (mn, fn) not in pan_worst or d < pan_worst[(mn, fn)][0]:
                    pan_worst[(mn, fn)] = (d, pan, tilt)
pan_min = min(v[0] for v in pan_worst.values())
for (mn, fn), (d, p, tl) in sorted(pan_worst.items(), key=lambda kv: kv[1][0])[:6]:
    print(f"   {mn:13s} <-> {fn:10s}: closest {d:5.1f} mm (pan {p:+d}, tilt {tl:+d})")
print(f"   smallest gap anywhere in the pan range: {pan_min:.1f} mm   [{time.time() - t0:.0f} s]")

# ---- 3. servo load -----------------------------------------------------------
print("3. SERVO LOAD")
PLA = 1.24e-3          # g per mm^3
FILL = 0.6             # printed parts weigh ~60% of solid at 3 walls + 20-25% infill (on the heavy side)
WEBCAM_G = 201.0       # NexiGo N660P, listed 0.444 lb; includes some of its cable
LASER_G = 25.0         # 12 x 45 mm metal laser module, generous


def props(shape, mass=None, solid_fill=FILL):
    v = shape.val()
    c = cq.Shape.centerOfMass(v)
    m = mass if mass is not None else v.Volume() * PLA * solid_fill
    return m, (c.x, c.y, c.z)


# tilting group, in the tilt frame (axis = X through the origin)
body_z0 = T.PLAT_TOP + T.CAM_STAND
cam_body_c = (0.0, 0.0, (body_z0 + T.PLAT_TOP + T.CAM_TOTAL_H) / 2)
cam_clip_c = (0.0, 0.0, T.PLAT_TOP + 8)
tilt_items = [
    ("tilt head (PLA)",) + props(head_parts["tilt head"]),
    ("thumbscrew (PLA)",) + props(T.make_thumbscrew(), solid_fill=1.0),
    ("laser",) + props(head_parts["laser"], mass=LASER_G),
    ("tilt horn", 1.5, (T.ARM_L_OUT + 3, 0, 0)),
    ("webcam body", WEBCAM_G * 0.75, cam_body_c),
    ("webcam clip", WEBCAM_G * 0.25, cam_clip_c),
]
m_tilt = sum(i[1] for i in tilt_items)
cy = sum(i[1] * i[2][1] for i in tilt_items) / m_tilt
cz = sum(i[1] * i[2][2] for i in tilt_items) / m_tilt
for n, m, c in tilt_items:
    print(f"   {n:18s} {m:6.1f} g   centre y {c[1]:+6.1f}  z {c[2]:+6.1f} mm")
print(f"   tilting total {m_tilt:.0f} g; centre of gravity {cy:+.1f} mm forward, {cz:+.1f} mm above the tilt axis")

STALL_5V = 1.9         # kg-cm, MG90S at 5 V (1.8 at 4.8 V, 2.2 at 6 V)
SLIDE = T.SLOT_Y       # webcam can slide +-10 mm to balance fore/aft
cy_bal = cy if abs(cy * m_tilt) > WEBCAM_G * SLIDE else 0.0       # can the slot zero it?
tq_bal = m_tilt * math.hypot(cy_bal, cz) / 10 / 1000              # kg-cm (worst angle)
tq_unbal = m_tilt * math.hypot(abs(cy) + WEBCAM_G * SLIDE / m_tilt, cz) / 10 / 1000
print(f"   tilt servo, webcam balanced : worst {tq_bal:.2f} kg-cm = {100 * tq_bal / STALL_5V:.0f}% of stall")
print(f"   tilt servo, webcam 10 mm off: worst {tq_unbal:.2f} kg-cm = {100 * tq_unbal / STALL_5V:.0f}% of stall")

# turning group (pan): yoke + tilt servo + pin + tilting group, about the pan axis
yoke_m, yoke_c = props(holders["pan yoke"])
pin_m, pin_c = props(pin, solid_fill=1.0)
pan_items = [("pan yoke (PLA)", yoke_m, yoke_c), ("tilt servo", 13.4, (T.ARM_L_OUT - 6, -5, T.TILT_Z)),
             ("tilt pin", pin_m, pin_c), ("pan horn", 1.5, (0, 0, T.DISC_BOT))]
m_pan = sum(i[1] for i in pan_items) + m_tilt
print(f"   turning total (on the pan servo) {m_pan:.0f} g")

worst_moment = 0.0
inertia = 0.0
for tilt in range(-90, 91, 15):
    a = math.radians(tilt)
    ty = cy * math.cos(a) - cz * math.sin(a)       # tilting group's CG in the yoke frame
    tz = cy * math.sin(a) + cz * math.cos(a) + T.TILT_Z
    tx = sum(i[1] * i[2][0] for i in tilt_items) / m_tilt
    xs = [(i[1], i[2][0], i[2][1]) for i in pan_items] + [(m_tilt, tx, ty)]
    gx = sum(m * x for m, x, _ in xs) / m_pan
    gy = sum(m * y for m, _, y in xs) / m_pan
    worst_moment = max(worst_moment, m_pan * math.hypot(gx, gy) / 10 / 1000)
# moment of inertia about the pan axis (point masses + webcam as a 123 mm bar)
for n, m, c in pan_items + tilt_items:
    r2 = c[0] ** 2 + c[1] ** 2
    inertia += m * r2 + (m * T.CAM_W ** 2 / 12 if n.startswith("webcam") else 0)
I_si = inertia * 1e-9                                 # g mm^2 -> kg m^2
alpha = STALL_5V * 0.0981 * 0.5 / I_si                # at half of stall torque
print(f"   pan servo: gravity torque 0 (vertical axis); side load on its shaft up to "
      f"{worst_moment:.2f} kg-cm (from the centre of gravity being off the axis)")
print(f"   pan inertia {inertia / 1e6:.2f} kg-cm^2 -> at half its stall torque it can still "
      f"swing at {math.degrees(alpha):,.0f} deg/s^2")
# ---- 4. laser beam vs the turret itself ---------------------------------------
print("4. LASER BEAM (does it hit the turret when aimed down?)")
front = T.LASER_Y0 + T.LASER_L
beam0 = T.cyl_y(front, front + 400, T.LASER_X, T.LASER_Z, 3.0)   # 3 mm wide, 400 mm long
yoke = holders["pan yoke"]
first_hit = None
for down in range(0, 50, 5):
    tilted = beam0.rotate((0, 0, 0), (1, 0, 0), -down).translate((0, 0, T.TILT_Z))
    hit = tilted.val().distance(yoke.val()) < 0.01 or tilted.val().distance(tilt_servo.val()) < 0.01
    for pan in range(-90, 91, 5):                 # base and key switch stay still; the beam turns
        b = tilted.rotate((0, 0, 0), (0, 0, 1), pan)
        if hit or any(b.val().distance(s.val()) < 0.01 for s in (fixed["base"], fixed["key switch"])):
            hit = True
            break
    if hit:
        first_hit = down
        break
cut = 90 - 70                                     # firmware NO_FIRE_BELOW = 70 -> 20 deg down
print(f"   beam clear of the turret down to {first_hit - 5} deg down at every pan angle, touches the base "
      f"at {first_hit}; firmware cuts the laser below {cut} deg down -> at least {first_hit - 5 - cut} deg of margin")
print(f"done in {time.time() - t0:.0f} s")
