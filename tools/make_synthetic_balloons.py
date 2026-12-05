"""
Create a training dataset of party balloons, labeled automatically.

Draws realistic latex party balloons (teardrop shape, knot, string, shine) and
pastes them into room scenes:
  - BLACK balloons (glossy, matte, satin)  -> labeled "black_balloon"
  - white, gray, silver, red, blue, gold... -> NOT labeled, so the model learns
    that only black counts
  - dark furniture, doors, vases, round black objects -> NOT labeled distractors

About a quarter of the images look like a dim room (dark and grainy), so the
model also learns to find the balloon in low light.

Backgrounds: photos of YOUR room work best. Take 50-100 with no balloon in view:
    python tools/capture_dataset.py --out datasets/backgrounds
If that folder is empty, drawn rooms (walls, blinds, doors, couches) are used.

Run from the project folder (with the .venv active):
    python tools/make_synthetic_balloons.py                 # 2000 train + 300 val images
    python tools/make_synthetic_balloons.py --train 5000    # more
    python tools/make_synthetic_balloons.py --dim 0.4       # more dim-room images

Output: datasets/synthetic_black_balloons/ (images/, labels/, data.yaml, preview.jpg)
"""

import argparse
import glob
import math
import os
import random

import cv2
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
W, H = 640, 480

# Base colors (BGR) of balloons that must NOT be detected.
OTHER_COLORS = {
    "white": (238, 238, 236), "cream": (215, 232, 240), "light gray": (195, 195, 192),
    "gray": (150, 150, 148), "silver": (185, 185, 190), "red": (35, 30, 200),
    "blue": (200, 100, 30), "light blue": (235, 190, 120), "green": (60, 170, 50),
    "yellow": (40, 215, 240), "pink": (180, 120, 245), "purple": (150, 50, 120),
    "orange": (25, 125, 245), "gold": (55, 165, 215), "rose gold": (140, 150, 215),
}
METALLIC = {"silver", "gold", "rose gold"}


def parse_args():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--train", type=int, default=2000, help="number of training images")
    p.add_argument("--val", type=int, default=300, help="number of validation images")
    p.add_argument("--backgrounds", default=os.path.join(ROOT, "datasets", "backgrounds"),
                   help="folder of balloon-free photos to use as backgrounds")
    p.add_argument("--out", default=os.path.join(ROOT, "datasets", "synthetic_black_balloons"))
    p.add_argument("--dim", type=float, default=0.25,
                   help="fraction of images that look like a dim room (0 to 1)")
    p.add_argument("--seed", type=int, default=0)
    return p.parse_args()


def _n(v):
    v = np.asarray(v, np.float32)
    return v / np.linalg.norm(v)


# ---- drawing one balloon ----------------------------------------------------

def render_balloon(rng, height, kind, env_color):
    """Return (bgr float32 HxWx3, alpha float32 HxW, knot_bottom (x, y)).

    kind: 'black' or a key of OTHER_COLORS.
    """
    ss = 2                                        # supersample for smooth edges
    b = height * ss / 2.25                        # half body height
    a = b * rng.uniform(0.78, 0.92)               # half body width
    taper = rng.uniform(0.35, 0.55)               # how pointed the bottom is
    knot_h, knot_w = b * rng.uniform(0.08, 0.12), a * rng.uniform(0.10, 0.15)
    pad = int(4 * ss)
    cw, ch = int(2 * a) + 2 * pad, int(2 * b + knot_h) + 2 * pad
    cx, cy = cw / 2, pad + b

    # silhouette: body (teardrop) + knot
    t = np.linspace(0, 2 * np.pi, 360, endpoint=False)
    yb = -b * np.cos(t)
    xb = a * np.sin(t) * (1 - taper * np.clip(yb / b, 0, 1) ** 2)
    body = np.stack([xb + cx, yb + cy], 1).astype(np.int32)
    knot = np.array([[cx - knot_w * 0.5, cy + b - knot_h * 0.3], [cx + knot_w * 0.5, cy + b - knot_h * 0.3],
                     [cx + knot_w, cy + b + knot_h], [cx - knot_w, cy + b + knot_h]], np.int32)
    mask = np.zeros((ch, cw), np.uint8)
    cv2.fillPoly(mask, [body], 255)
    cv2.fillPoly(mask, [knot], 255)

    # surface normals of the (tapered) ellipsoid
    yy, xx = np.mgrid[0:ch, 0:cw].astype(np.float32)
    u = (yy - cy) / b
    wf = 1 - taper * np.clip(u, 0, 1) ** 2
    nx = (xx - cx) / (a * np.maximum(wf, 0.2))
    ny = u
    nz = np.sqrt(np.clip(1 - nx ** 2 - ny ** 2, 0, 1))
    n = np.stack([nx, ny, nz], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-6

    key = _n([rng.uniform(-0.8, 0.8), rng.uniform(-1.0, -0.1), rng.uniform(0.5, 1.2)])
    fill = _n([-key[0] * rng.uniform(0.3, 1), rng.uniform(-0.3, 0.6), 0.8])
    view = np.array([0, 0, 1], np.float32)
    diff = np.clip(n @ key, 0, 1)
    diff2 = np.clip(n @ fill, 0, 1)
    rim = (1 - nz) ** 3
    env = np.asarray(env_color, np.float32)

    if kind == "black":
        style = rng.choice(["glossy", "glossy", "matte", "satin"])
        base = np.array([rng.uniform(8, 38)] * 3, np.float32) + \
            np.array([rng.uniform(-4, 4) for _ in range(3)], np.float32)
        amb, kd = rng.uniform(0.6, 1.0), rng.uniform(0.4, 1.2)
        ks, shin = {"glossy": (rng.uniform(0.6, 1.0), rng.uniform(25, 90)),
                    "satin": (rng.uniform(0.25, 0.5), rng.uniform(6, 20)),
                    "matte": (rng.uniform(0.05, 0.18), rng.uniform(4, 10))}[style]
        rim_k = rng.uniform(0.05, 0.25)
    else:
        base = np.array(OTHER_COLORS[kind], np.float32) * rng.uniform(0.85, 1.05)
        amb, kd = rng.uniform(0.35, 0.55), rng.uniform(0.45, 0.7)
        ks, shin = (rng.uniform(0.6, 1.0), rng.uniform(30, 120)) if kind in METALLIC \
            else (rng.uniform(0.25, 0.7), rng.uniform(15, 60))
        rim_k = rng.uniform(0.0, 0.15)

    half1 = _n(key + view)
    half2 = _n(fill + view)
    spec = np.clip(n @ half1, 0, 1) ** shin + 0.35 * np.clip(n @ half2, 0, 1) ** (shin * 0.7)
    shade = amb * 0.5 + kd * (0.75 * diff + 0.25 * diff2)
    col = base[None, None] * shade[..., None]
    if kind in METALLIC:   # metal reflects its surroundings
        col = col * 0.7 + env[None, None] * (0.3 * (0.5 + 0.5 * n[..., 1:2]))
    col += 255 * ks * spec[..., None] + env[None, None] * rim_k * rim[..., None]

    # knot is a bit darker/matte
    kmask = np.zeros((ch, cw), np.uint8)
    cv2.fillPoly(kmask, [knot], 255)
    col[kmask > 0] = base * rng.uniform(0.6, 0.9)

    if kind != "black":
        # A gray/white/colored balloon must never look black, or the labels
        # would contradict each other. Brighten it if the lighting made it dark.
        inside = mask > 0
        mean_v = col[inside].max(axis=1).mean()
        target = 0.75 * float(base.max())
        if mean_v < target:
            col = col * (target / max(mean_v, 1.0))

    col = cv2.resize(np.clip(col, 0, 255), (cw // ss, ch // ss), interpolation=cv2.INTER_AREA)
    alpha = cv2.resize(mask.astype(np.float32) / 255, (cw // ss, ch // ss), interpolation=cv2.INTER_AREA)
    return col.astype(np.float32), alpha, (cw / ss / 2, (cy + b + knot_h) / ss)


def rotate(col, alpha, knot, angle):
    h, w = alpha.shape
    m = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1.0)
    cos, sin = abs(m[0, 0]), abs(m[0, 1])
    nw, nh = int(h * sin + w * cos) + 2, int(h * cos + w * sin) + 2
    m[0, 2] += nw / 2 - w / 2
    m[1, 2] += nh / 2 - h / 2
    col = cv2.warpAffine(col, m, (nw, nh), flags=cv2.INTER_LINEAR)
    alpha = cv2.warpAffine(alpha, m, (nw, nh), flags=cv2.INTER_LINEAR)
    kx, ky = m @ np.array([knot[0], knot[1], 1.0])
    return col, alpha, (kx, ky)


def draw_string(img, rng, start, length):
    color = rng.choice([(235, 235, 235), (200, 200, 200), (40, 40, 40), (190, 190, 200)])
    x, y = start
    pts = []
    phase, amp, freq = rng.uniform(0, 6.28), rng.uniform(2, 15), rng.uniform(1, 4)
    for i in range(30):
        f = i / 29
        pts.append((x + amp * math.sin(phase + f * freq * 3.14) * f, y + f * length))
    cv2.polylines(img, [np.array(pts, np.int32)], False, color, int(rng.choice([1, 1, 2])), cv2.LINE_AA)


def paste(img, col, alpha, x0, y0):
    """Alpha-blend a patch at (x0, y0); return the clipped (x0, y0, x1, y1) actually drawn."""
    h, w = alpha.shape
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if X1 <= X0 or Y1 <= Y0:
        return None
    a = alpha[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, None]
    c = col[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    region = img[Y0:Y1, X0:X1].astype(np.float32)
    img[Y0:Y1, X0:X1] = (c * a + region * (1 - a)).astype(np.uint8)
    return X0, Y0, X1, Y1


# ---- backgrounds ------------------------------------------------------------

def drawn_room(rng):
    wall = np.array(rng.choice([(200, 215, 230), (225, 230, 235), (190, 200, 205), (170, 190, 210),
                                (235, 238, 240), (150, 165, 180), (210, 210, 205)]), np.float32)
    wall *= rng.uniform(0.6, 1.1)
    img = np.ones((H, W, 3), np.float32) * wall
    gx = np.linspace(rng.uniform(0.75, 1.0), rng.uniform(0.75, 1.0), W)[None, :, None]
    gy = np.linspace(rng.uniform(0.8, 1.05), rng.uniform(0.7, 1.0), H)[:, None, None]
    img *= gx * gy
    img = np.clip(img, 0, 255).astype(np.uint8)

    for _ in range(rng.randint(0, 2)):          # vertical blinds / curtains
        x0 = rng.randint(0, W - 100)
        x1 = min(W, x0 + rng.randint(100, 300))
        period = rng.randint(18, 45)
        light = rng.uniform(170, 235)
        for x in range(x0, x1):
            s = light * (0.8 + 0.2 * abs(((x - x0) % period) / period - 0.5) * 2)
            img[:, x] = (s, s, s * rng.uniform(0.97, 1.02))
    for _ in range(rng.randint(0, 3)):          # doors, frames, windows, TVs (often dark)
        x, y = rng.randint(-50, W), rng.randint(-50, H)
        w, h = rng.randint(30, 250), rng.randint(30, 400)
        c = rng.choice([rng.uniform(10, 50), rng.uniform(60, 150), rng.uniform(200, 250)])
        cv2.rectangle(img, (x, y), (x + w, y + h), (c, c, c * rng.uniform(0.9, 1.1)), -1)
    if rng.random() < 0.5:                      # couch / bed along the bottom
        top = rng.randint(int(H * 0.6), H - 20)
        c = rng.uniform(30, 200)
        cv2.rectangle(img, (rng.randint(-100, 200), top), (rng.randint(400, 740), H), (c, c, c * 1.05), -1)
    for _ in range(rng.randint(0, 2)):          # round dark objects that are NOT balloons
        x, y, r = rng.randint(0, W), rng.randint(0, H), rng.randint(10, 60)
        c = rng.uniform(10, 45)
        shape = rng.choice(["circle", "vase", "lamp"])
        if shape == "circle":
            cv2.circle(img, (x, y), r, (c, c, c), -1)
            cv2.circle(img, (x, y), r, (c + 60, c + 60, c + 60), 2)
        elif shape == "vase":
            cv2.ellipse(img, (x, y), (r, int(r * 1.1)), 0, 0, 360, (c, c, c), -1)
            cv2.rectangle(img, (x - r // 3, y - int(r * 1.6)), (x + r // 3, y), (c, c, c), -1)
        else:
            cv2.rectangle(img, (x - r, y), (x + r, y + r // 2), (c, c, c), -1)
    noise = np.random.default_rng(rng.randint(0, 10 ** 9)).normal(0, 3, img.shape)
    return np.clip(img + noise, 0, 255).astype(np.uint8)


def load_backgrounds(folder):
    files = []
    for ext in ("jpg", "jpeg", "png", "JPG", "JPEG", "PNG"):
        files += glob.glob(os.path.join(folder, f"*.{ext}"))
    return sorted(files)


def background(rng, files):
    if files and rng.random() < 0.8:
        img = cv2.imread(rng.choice(files))
        if img is not None:
            h, w = img.shape[:2]
            s = max(W / w, H / h) * rng.uniform(1.0, 1.4)       # random zoom + crop
            img = cv2.resize(img, (int(w * s) + 1, int(h * s) + 1))
            y, x = rng.randint(0, img.shape[0] - H), rng.randint(0, img.shape[1] - W)
            img = img[y:y + H, x:x + W]
            return cv2.flip(img, 1) if rng.random() < 0.5 else img
    return drawn_room(rng)


# ---- camera-like effects -----------------------------------------------------

def camera_effects(img, rng, dim_frac):
    f = img.astype(np.float32)
    dim = rng.random() < dim_frac
    if dim:                                                           # dim room: dark and grainy
        f = f * rng.uniform(0.15, 0.5)
    else:
        f = f * rng.uniform(0.7, 1.25) + rng.uniform(-20, 20)        # exposure
    f *= np.array([rng.uniform(0.9, 1.1), 1, rng.uniform(0.9, 1.1)])  # white balance
    if rng.random() < 0.4:
        k = rng.choice([3, 5])
        f = cv2.GaussianBlur(f, (k, k), 0)
    if rng.random() < 0.2:                                            # motion blur
        k = rng.randint(5, 11)
        kern = np.zeros((k, k), np.float32)
        kern[k // 2] = 1 / k
        m = cv2.getRotationMatrix2D((k / 2, k / 2), rng.uniform(0, 180), 1)
        f = cv2.filter2D(f, -1, cv2.warpAffine(kern, m, (k, k)))
    grain = rng.uniform(4, 10) if dim else rng.uniform(1, 6)
    f += np.random.default_rng(rng.randint(0, 10 ** 9)).normal(0, grain, f.shape)
    img = np.clip(f, 0, 255).astype(np.uint8)
    q = rng.randint(55, 95)
    return cv2.imdecode(cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, q])[1], cv2.IMREAD_COLOR)


# ---- one training image -----------------------------------------------------

def make_image(rng, bg_files, dim_frac):
    img = background(rng, bg_files)
    env = img.reshape(-1, 3).mean(0)

    n_black = rng.choices([0, 1, 2, 3], weights=[15, 60, 18, 7])[0]
    n_other = rng.choices([0, 1, 2, 3, 4], weights=[30, 25, 20, 15, 10])[0]
    if n_black == 0 and n_other == 0:
        n_other = rng.randint(0, 2)
    others = [rng.choice(list(OTHER_COLORS)) for _ in range(n_other)]
    if others and rng.random() < 0.5:   # make white/gray/silver extra common: hardest negatives
        others[0] = rng.choice(["white", "light gray", "gray", "silver"])

    kinds = others + ["black"] * n_black
    rng.shuffle(kinds)
    boxes = []
    for kind in kinds:
        height = int(min(H * 0.9, 18 + rng.paretovariate(1.6) * 25))   # many small, some big
        col, alpha, knot = render_balloon(rng, height, kind, env)
        col, alpha, knot = rotate(col, alpha, knot, rng.uniform(-25, 25))
        h, w = alpha.shape
        x0 = rng.randint(-w // 3, W - 2 * w // 3)
        y0 = rng.randint(-h // 3, H - 2 * h // 3)
        if rng.random() < 0.8:
            draw_string(img, rng, (x0 + knot[0], y0 + knot[1]), rng.uniform(0.5, 3) * height)
        drawn = paste(img, col, alpha, x0, y0)
        if kind == "black" and drawn:
            ys, xs = np.nonzero(alpha > 0.5)
            xs, ys = xs + x0, ys + y0
            keep = (xs >= 0) & (xs < W) & (ys >= 0) & (ys < H)
            if keep.sum() >= 0.4 * len(xs) and keep.sum() > 30:     # mostly in frame
                boxes.append((xs[keep].min(), ys[keep].min(), xs[keep].max(), ys[keep].max()))
            # (balloons mostly out of frame stay unlabeled; that's fine at the edge)

    # skin-colored hand partly over a black balloon sometimes (still a balloon)
    if boxes and rng.random() < 0.15:
        x0, y0, x1, y1 = boxes[0]
        skin = (rng.uniform(90, 170), rng.uniform(130, 190), rng.uniform(180, 235))
        cx, cy = rng.randint(x0, x1 + 1), rng.randint(y0, y1 + 1)
        for i in range(4):
            cv2.ellipse(img, (cx + i * max(4, (x1 - x0) // 8), cy), (max(3, (x1 - x0) // 16), max(8, (y1 - y0) // 3)),
                        rng.uniform(-20, 20), 0, 360, skin, -1, cv2.LINE_AA)

    return camera_effects(img, rng, dim_frac), boxes


def write_split(rng, n, part, out, bg_files, dim_frac):
    os.makedirs(os.path.join(out, "images", part), exist_ok=True)
    os.makedirs(os.path.join(out, "labels", part), exist_ok=True)
    samples = []
    for i in range(n):
        img, boxes = make_image(rng, bg_files, dim_frac)
        name = f"syn_{part}_{i:05d}"
        cv2.imwrite(os.path.join(out, "images", part, name + ".jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 92])
        with open(os.path.join(out, "labels", part, name + ".txt"), "w") as f:
            for (x0, y0, x1, y1) in boxes:
                f.write(f"0 {(x0 + x1) / 2 / W:.6f} {(y0 + y1) / 2 / H:.6f} "
                        f"{(x1 - x0 + 1) / W:.6f} {(y1 - y0 + 1) / H:.6f}\n")
        if len(samples) < 24:
            samples.append((img, boxes))
        if (i + 1) % 100 == 0 or i + 1 == n:
            print(f"\r  {part}: {i + 1}/{n}", end="", flush=True)
    print()
    return samples


def preview(samples, path):
    tiles = []
    for img, boxes in samples:
        t = img.copy()
        for (x0, y0, x1, y1) in boxes:
            cv2.rectangle(t, (int(x0), int(y0)), (int(x1), int(y1)), (0, 255, 0), 2)
        tiles.append(cv2.resize(t, (320, 240)))
    while len(tiles) % 4:
        tiles.append(np.zeros((240, 320, 3), np.uint8))
    cv2.imwrite(path, np.vstack([np.hstack(tiles[i:i + 4]) for i in range(0, len(tiles), 4)]))


def main():
    args = parse_args()
    rng = random.Random(args.seed)
    bg_files = load_backgrounds(args.backgrounds)
    print(f"Backgrounds: {len(bg_files)} photos from {args.backgrounds}"
          + ("" if bg_files else " (none found, using drawn rooms; your own room photos work better)"))
    samples = write_split(rng, args.train, "train", args.out, bg_files, args.dim)
    write_split(rng, args.val, "val", args.out, bg_files, args.dim)
    with open(os.path.join(args.out, "data.yaml"), "w") as f:
        f.write(f"path: {os.path.abspath(args.out)}\ntrain: images/train\nval: images/val\n"
                "names:\n  0: black_balloon\n")
    preview(samples, os.path.join(args.out, "preview.jpg"))
    print(f"Done: {os.path.abspath(args.out)}\n  Open preview.jpg: green boxes should be on BLACK balloons only.")


if __name__ == "__main__":
    main()
