import os
os.environ["TURRET_CAMERA"] = "laptop"
import math, cadquery as cq
import servo_turret_cad as T
from render import mesh, draw, sheet
import matplotlib.pyplot as plt

def laptop(x0=110, yh=-70):
    """30 x 21 cm laptop on the table to the right of the turret. Screen and its camera face +Y (toward the balloon),
    so the keyboard sits on the +Y side of the hinge."""
    zt = T.BASE_BOT + 16
    base = T.box(x0, x0 + 300, yh, yh + 210, T.BASE_BOT, zt)
    scr = (cq.Workplane("XY").box(300, 6, 200).translate((x0 + 150, -3, 100))
           .rotate((x0 + 150, 0, 0), (x0 + 151, 0, 0), -12).translate((0, yh, zt)))
    top = zt + 200 * math.cos(math.radians(12)) - 8
    ycam = yh - 200 * math.sin(math.radians(12)) + 1
    cam = T.cyl_y(ycam, ycam + 4, x0 + 150, top, 7)
    return [("laptop", base, "#9aa3ad"), ("laptop screen", scr, "#5b6470")]


def balloon(y=360, z=150, x=40):
    b = cq.Workplane("XY").sphere(55).translate((x, y, z))
    return [("balloon", b, "#1b1b1b"), ("knot", T.cyl_z(x, y, z - 70, z - 52, 8), "#1b1b1b")]

p0 = cq.Vector(0, 20, T.TILT_Z + T.LASER_Z); p1 = cq.Vector(40, 360, 150)
d = p1 - p0
beam = cq.Solid.makeCylinder(1.5, d.Length, p0, d.normalized())
ang_pan = -math.degrees(math.atan2(40, 340)); ang_tilt = math.degrees(math.atan2(150 - p0.z, 340))
turret = T.assembly(ang_tilt, ang_pan)
scene = [(n, mesh(s), c) for n, s, c in turret + laptop() + balloon() + [("beam", cq.Workplane().add(beam), "#e02020")]]
sheet(scene, [(22, 35, "")], "renders/laptop_camera_scene.png",
      "Laptop-camera version: laptop sits still beside the turret, its camera facing the balloon", size=(10, 7.5))
alone = [(n, mesh(s), c) for n, s, c in T.assembly(0, 0)]
sheet(alone, [(18, 125, "front left"), (5, 90, "front"), (25, -40, "back right")],
      "renders/laptop_camera_turret.png", "Laptop-camera version: smaller head that only holds the laser")
names = {"base": "base (same as before)", "pan_yoke": "pan yoke (narrower)", "tilt_head": "tilt head (laser only)", "tilt_pin": "tilt pin (same)"}
fig = plt.figure(figsize=(15, 4), dpi=110)
for i, k in enumerate(T.PRINTED):
    ax = fig.add_subplot(1, 4, i + 1, projection="3d")
    draw(ax, [(k, mesh(T.for_printing(k), 0.15), "#d9822b")], 25, -55); ax.set_title(names[k], fontsize=11)
fig.suptitle("Laptop-camera version: the 4 printed parts, as they sit on the print bed", fontsize=13, fontweight="bold")
plt.subplots_adjust(left=0, right=1, bottom=0, top=0.86, wspace=0)
fig.savefig("renders/laptop_camera_parts.png", facecolor="white"); plt.close(fig)
print("ok")
