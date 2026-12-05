"""Pictures of the turret for the guide (matplotlib, no GUI needed)."""
import os
import tempfile

import cadquery as cq
import matplotlib
import numpy as np
import trimesh

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import to_rgb  # noqa: E402
from mpl_toolkits.mplot3d.art3d import Poly3DCollection  # noqa: E402

import webcam_turret_cad as T  # noqa: E402

OUT = os.path.join(T.HERE, "renders")
LIGHT = np.array([0.4, -0.6, 0.75])
LIGHT /= np.linalg.norm(LIGHT)


def mesh(shape, tol=0.25):
    with tempfile.NamedTemporaryFile(suffix=".stl", delete=False) as f:
        p = f.name
    cq.exporters.export(shape, p, tolerance=tol, angularTolerance=0.25)
    m = trimesh.load(p)
    os.unlink(p)
    return m


def draw(ax, items, elev, azim, lim=None):
    for _, m, col in items:
        tris = m.vertices[m.faces]
        shade = 0.45 + 0.55 * np.clip(m.face_normals @ LIGHT, 0, 1)
        fc = np.clip(np.array(to_rgb(col))[None, :] * shade[:, None] + 0.08, 0, 1)
        ax.add_collection3d(Poly3DCollection(tris, facecolors=fc, edgecolors=fc, linewidths=0.15))
    allv = np.vstack([m.vertices for _, m, _ in items])
    lo, hi = allv.min(0), allv.max(0)
    c = (lo + hi) / 2
    r = (hi - lo).max() / 2 if lim is None else lim
    ax.set_xlim(c[0] - r, c[0] + r)
    ax.set_ylim(c[1] - r, c[1] + r)
    ax.set_zlim(c[2] - r, c[2] + r)
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()


def sheet(panels, path, title, size):
    fig = plt.figure(figsize=size, dpi=110)
    for i, (items, elev, azim, sub, lim) in enumerate(panels):
        ax = fig.add_subplot(1, len(panels), i + 1, projection="3d")
        draw(ax, items, elev, azim, lim)
        ax.set_title(sub, fontsize=11)
    fig.suptitle(title, fontsize=14, fontweight="bold")
    plt.subplots_adjust(left=0, right=1, bottom=0, top=0.88, wspace=0)
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def beam(tilt, pan, length=110):
    """Red line showing where the laser points (pictures only)."""
    y0 = T.LASER_Y0 + T.LASER_L
    b = T.cyl_y(y0, y0 + length, T.LASER_X, T.LASER_Z, 1.6)
    b = b.rotate((0, 0, 0), (1, 0, 0), tilt).translate((0, 0, T.TILT_Z)).rotate((0, 0, 0), (0, 0, 1), pan)
    return ("beam", mesh(b), "#ff2020")


def asm(tilt, pan, with_beam=False):
    items = [(n, mesh(s), c) for n, s, c in T.assembly(tilt, pan)]
    return items + [beam(tilt, pan)] if with_beam else items


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    home = asm(0, 0, True)
    sheet([(home, 18, 125, "front left", None), (home, 5, 90, "front", None), (home, 25, -40, "back right", None)],
          os.path.join(OUT, "assembly.png"),
          "Webcam laser turret (orange = printed, blue = servos, gold = laser, dark = webcam)", (15, 5.6))
    L = 120
    sheet([(asm(90, 0, True), 12, 150, "tilt +90: straight up", L), (asm(-90, 0, True), 12, 150, "tilt -90: straight down", L),
           (asm(0, 90, True), 55, 120, "pan +90: full left", L), (asm(0, -90, True), 55, 120, "pan -90: full right", L)],
          os.path.join(OUT, "range_of_motion.png"), "Full range: 180 degrees up-down and 180 degrees left-right", (17, 5))
    names = {"base": "base (upside down)", "pan_yoke": "pan yoke", "tilt_head": "tilt head (on its back edge)",
             "tilt_pin": "tilt pin", "tripod_thumbscrew": "tripod thumbscrew"}
    fig = plt.figure(figsize=(17, 4), dpi=110)
    for i, k in enumerate(T.PRINTED):
        ax = fig.add_subplot(1, 5, i + 1, projection="3d")
        draw(ax, [(k, mesh(T.for_printing(k), 0.05), "#d9822b")], 25, -55)
        ax.set_title(names[k], fontsize=11)
    fig.suptitle("The 5 printed parts, as they sit on the print bed", fontsize=13, fontweight="bold")
    plt.subplots_adjust(left=0, right=1, bottom=0, top=0.86, wspace=0)
    fig.savefig(os.path.join(OUT, "parts.png"), facecolor="white")
    plt.close(fig)
    EXP = {"pan servo": (0, 0, -55), "pan horn": (0, 0, -15), "pan yoke": (0, 0, 25), "tilt servo": (-55, 0, 25),
           "tilt horn": (-30, 0, 75), "tilt pin": (40, 0, 25), "tilt head": (0, 0, 75), "laser": (0, 80, 70),
           "thumbscrew": (0, 0, 50), "webcam": (0, 0, 135), "laser screws": (0, 0, 58)}
    exp = [(n, mesh(s.translate(EXP.get(n, (0, 0, 0)))), c) for n, s, c in T.assembly(0, 0)]
    fig = plt.figure(figsize=(9, 10), dpi=110)
    ax = fig.add_subplot(1, 1, 1, projection="3d")
    draw(ax, exp, 12, 125, 120)
    fig.suptitle("Exploded view", fontsize=14, fontweight="bold")
    plt.subplots_adjust(left=0, right=1, bottom=0, top=0.95)
    fig.savefig(os.path.join(OUT, "exploded.png"), facecolor="white")
    plt.close(fig)
    print("ok")
