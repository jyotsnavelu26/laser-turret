import os, tempfile
import numpy as np, trimesh, cadquery as cq
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from matplotlib.colors import to_rgb
import servo_turret_cad as T

def mesh(shape, tol=0.3):
    with tempfile.NamedTemporaryFile(suffix=".stl", delete=False) as f: p = f.name
    cq.exporters.export(shape, p, tolerance=tol, angularTolerance=0.3)
    m = trimesh.load(p); os.unlink(p); return m
LIGHT = np.array([0.4, -0.6, 0.75]); LIGHT /= np.linalg.norm(LIGHT)
def draw(ax, items, elev, azim):
    for name, m, col in items:
        tris = m.vertices[m.faces]; n = m.face_normals
        shade = 0.45 + 0.55 * np.clip(n @ LIGHT, 0, 1)
        fc = np.clip(np.array(to_rgb(col))[None, :] * shade[:, None] + 0.08, 0, 1)
        ax.add_collection3d(Poly3DCollection(tris, facecolors=fc, edgecolors="none", linewidths=0))
    allv = np.vstack([m.vertices for _, m, _ in items])
    lo, hi = allv.min(0), allv.max(0); c = (lo + hi) / 2; r = (hi - lo).max() / 2
    ax.set_xlim(c[0]-r, c[0]+r); ax.set_ylim(c[1]-r, c[1]+r); ax.set_zlim(c[2]-r, c[2]+r)
    ax.set_box_aspect((1, 1, 1)); ax.view_init(elev=elev, azim=azim); ax.set_axis_off()
def sheet(items, views, path, title, size=(14, 5.4)):
    fig = plt.figure(figsize=size, dpi=110)
    for i, (elev, azim, sub) in enumerate(views):
        ax = fig.add_subplot(1, len(views), i + 1, projection="3d"); draw(ax, items, elev, azim); ax.set_title(sub, fontsize=11)
    fig.suptitle(title, fontsize=14, fontweight="bold")
    plt.subplots_adjust(left=0, right=1, bottom=0, top=0.9, wspace=0)
    fig.savefig(path, facecolor="white"); plt.close(fig)
if __name__ == "__main__":
    asm = [(n, mesh(s), c) for n, s, c in T.assembly(0, 0)]
    sheet(asm, [(18, 125, "front left"), (5, 90, "front"), (25, -40, "back right")],
          "renders/assembly.png", "Servo laser turret (orange = printed, blue = servos, gold = laser, dark = webcam)")
    mv = [(n, mesh(s), c) for n, s, c in T.assembly(30, 35)]
    sheet(mv, [(15, 125, "panned 35°, tilted 30°"), (0, 0, "side view, tilted 30°")], "renders/assembly_moving.png", "Moving", size=(10, 5.4))
    names = {"base": "base (print upside down)", "pan_yoke": "pan yoke", "tilt_head": "tilt head (upside down)", "tilt_pin": "tilt pin"}
    fig = plt.figure(figsize=(15, 4), dpi=110)
    for i, k in enumerate(T.PRINTED):
        ax = fig.add_subplot(1, 4, i + 1, projection="3d")
        draw(ax, [(k, mesh(T.for_printing(k), 0.15), "#d9822b")], 25, -55); ax.set_title(names[k], fontsize=11)
    fig.suptitle("The 4 printed parts, as they sit on the print bed", fontsize=13, fontweight="bold")
    plt.subplots_adjust(left=0, right=1, bottom=0, top=0.86, wspace=0)
    fig.savefig("renders/parts.png", facecolor="white"); plt.close(fig)
    EXP = {"pan servo": (0,0,-45), "pan horn": (0,0,-12), "pan yoke": (0,0,25), "tilt servo": (-45,0,25), "tilt horn": (-28,0,60),
           "tilt pin": (35,0,25), "tilt head": (0,0,60), "laser": (0,70,60), "webcam": (0,0,110)}
    exp = [(n, mesh(s.translate(EXP.get(n,(0,0,0)))), c) for n, s, c in T.assembly(0, 0)]
    fig = plt.figure(figsize=(9, 9), dpi=110); ax = fig.add_subplot(1, 1, 1, projection="3d"); draw(ax, exp, 12, 125)
    fig.suptitle("Exploded view", fontsize=14, fontweight="bold"); plt.subplots_adjust(left=0, right=1, bottom=0, top=0.95)
    fig.savefig("renders/exploded.png", facecolor="white"); plt.close(fig)
    print("ok")
