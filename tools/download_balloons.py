"""
Download labeled balloon photos from Google's Open Images dataset, keep the
dark / black ones, and save them in YOLO format, ready for training.

Run from the project folder (with the .venv active):
    python tools/download_balloons.py            # validation + test splits (quick start)
    python tools/download_balloons.py --train    # also the big train split (many more images,
                                                 #   downloads a ~1.2 GB label file first)

Output: datasets/openimages_black_balloons/
    images/train, images/val      photos
    labels/train, labels/val      one .txt per photo, YOLO boxes
    data.yaml                     point the trainer at this
    preview.jpg                   a grid of kept photos with boxes, to eyeball quality
    sources.csv                   which Open Images photo each file came from

Open Images: boxes are CC BY 4.0, photos are CC BY 2.0 (each by its Flickr author).
Fine for a personal project; credit Open Images if you publish the model.
"""

import argparse
import csv
import os
import random
import sys
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np

LABELS_BASE = "https://storage.googleapis.com/openimages/2018_04"
IMAGE_URL = "https://open-images-dataset.s3.amazonaws.com/{split}/{image_id}.jpg"
CLASS_NAME = "Balloon"

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def parse_args():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--train", action="store_true", help="also use the large train split")
    p.add_argument("--dark-v", type=int, default=90,
                   help="a balloon counts as black if its median brightness (0-255) is at or below this")
    p.add_argument("--max-images", type=int, default=0, help="stop after this many balloon photos (0 = all)")
    p.add_argument("--negatives", type=float, default=0.25,
                   help="also keep colored-balloon photos with no labels, as this fraction of the "
                        "black ones, so the model learns red/blue balloons are NOT targets")
    p.add_argument("--val-frac", type=float, default=0.15, help="fraction held out for validation")
    p.add_argument("--max-side", type=int, default=1024, help="shrink photos so the long side is at most this")
    p.add_argument("--workers", type=int, default=16, help="parallel downloads")
    p.add_argument("--out", default=os.path.join(ROOT, "datasets", "openimages_black_balloons"))
    p.add_argument("--labels-base", default=LABELS_BASE, help=argparse.SUPPRESS)   # for testing
    p.add_argument("--image-url", default=IMAGE_URL, help=argparse.SUPPRESS)       # for testing
    return p.parse_args()


# ---- downloading ------------------------------------------------------------

def download(url, dest):
    """Download url to dest (skipped if already there), showing progress."""
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return dest
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    tmp = dest + ".part"
    print(f"Downloading {url}")
    with urllib.request.urlopen(url, timeout=60) as r, open(tmp, "wb") as f:
        total = int(r.headers.get("Content-Length") or 0)
        done = 0
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)
            done += len(chunk)
            if total:
                print(f"\r  {done / 1e6:7.1f} / {total / 1e6:.1f} MB", end="", flush=True)
    print()
    os.replace(tmp, dest)
    return dest


def fetch_image(url):
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            data = np.frombuffer(r.read(), np.uint8)
        return cv2.imdecode(data, cv2.IMREAD_COLOR)
    except Exception:
        return None


# ---- labels -----------------------------------------------------------------

def find_class_id(path):
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.reader(f):
            if len(row) >= 2 and row[1].strip().lower() == CLASS_NAME.lower():
                return row[0]
    raise SystemExit(f"Could not find class '{CLASS_NAME}' in {path}")


def read_boxes(path, class_id):
    """Return {image_id: [box dicts]} for balloon boxes in one split."""
    boxes = defaultdict(list)
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["LabelName"] != class_id:
                continue
            boxes[row["ImageID"]].append({
                "x0": float(row["XMin"]), "x1": float(row["XMax"]),
                "y0": float(row["YMin"]), "y1": float(row["YMax"]),
                "group": row.get("IsGroupOf") == "1",
                "depiction": row.get("IsDepiction") == "1",
            })
    return boxes


# ---- deciding which balloons are black --------------------------------------

def box_darkness(img, b):
    """Median brightness of the middle of the box (edges trimmed so background
    and the string don't count). Lower = darker."""
    h, w = img.shape[:2]
    bw, bh = b["x1"] - b["x0"], b["y1"] - b["y0"]
    x0, x1 = int((b["x0"] + 0.2 * bw) * w), int((b["x1"] - 0.2 * bw) * w)
    y0, y1 = int((b["y0"] + 0.2 * bh) * h), int((b["y1"] - 0.2 * bh) * h)
    crop = img[max(0, y0):max(y0 + 1, y1), max(0, x0):max(x0 + 1, x1)]
    if crop.size == 0:
        return 255.0
    v = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)[:, :, 2]
    return float(np.median(v))


def classify(img, boxes, dark_v):
    """Return ('positive', dark_boxes) / ('negative', []) / ('skip', [])."""
    if any(b["depiction"] for b in boxes):          # drawings, prints, toys
        return "skip", []
    dark, colored = [], 0
    for b in boxes:
        if box_darkness(img, b) <= dark_v:
            if b["group"]:                           # one box around a whole bunch: too vague
                return "skip", []
            dark.append(b)
        else:
            colored += 1
    if dark:
        return "positive", dark
    if colored:
        return "negative", []
    return "skip", []


def shrink(img, max_side):
    h, w = img.shape[:2]
    s = max_side / max(h, w)
    if s < 1:
        img = cv2.resize(img, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
    return img


def yolo_lines(boxes):
    lines = []
    for b in boxes:
        xc, yc = (b["x0"] + b["x1"]) / 2, (b["y0"] + b["y1"]) / 2
        bw, bh = b["x1"] - b["x0"], b["y1"] - b["y0"]
        lines.append(f"0 {xc:.6f} {yc:.6f} {bw:.6f} {bh:.6f}")
    return lines


def make_preview(samples, out_path, n=48, tile=200):
    tiles = []
    for img, boxes in samples[:n]:
        t = img.copy()
        h, w = t.shape[:2]
        for b in boxes:
            cv2.rectangle(t, (int(b["x0"] * w), int(b["y0"] * h)), (int(b["x1"] * w), int(b["y1"] * h)),
                          (0, 255, 0), max(2, w // 200))
        tiles.append(cv2.resize(t, (tile, tile)))
    if not tiles:
        return
    while len(tiles) % 8:
        tiles.append(np.zeros((tile, tile, 3), np.uint8))
    rows = [np.hstack(tiles[i:i + 8]) for i in range(0, len(tiles), 8)]
    cv2.imwrite(out_path, np.vstack(rows))


# ---- main -------------------------------------------------------------------

def main():
    args = parse_args()
    cache = os.path.join(ROOT, "datasets", "_openimages_cache")

    classes = download(f"{args.labels_base}/class-descriptions-boxable.csv",
                       os.path.join(cache, "class-descriptions-boxable.csv"))
    class_id = find_class_id(classes)
    print(f"'{CLASS_NAME}' class id: {class_id}")

    splits = ["validation", "test"] + (["train"] if args.train else [])
    todo = []   # (split, image_id, boxes)
    for split in splits:
        csv_path = download(f"{args.labels_base}/{split}/{split}-annotations-bbox.csv",
                            os.path.join(cache, f"{split}-annotations-bbox.csv"))
        found = read_boxes(csv_path, class_id)
        print(f"{split}: {len(found)} photos with balloons")
        todo += [(split, iid, bxs) for iid, bxs in found.items()]

    random.Random(0).shuffle(todo)
    if args.max_images:
        todo = todo[:args.max_images]
    print(f"Checking {len(todo)} photos for black balloons (this can take a while)...")

    def work(item):
        split, iid, bxs = item
        img = fetch_image(args.image_url.format(split=split, image_id=iid))
        if img is None:
            return None
        kind, keep = classify(img, bxs, args.dark_v)
        return (split, iid, kind, keep, shrink(img, args.max_side)) if kind != "skip" else None

    positives, negatives, failed = [], [], 0
    with ThreadPoolExecutor(args.workers) as pool:
        for i, res in enumerate(pool.map(work, todo), 1):
            if res is None:
                failed += 1
            elif res[2] == "positive":
                positives.append(res)
            else:
                negatives.append(res)
            if i % 50 == 0 or i == len(todo):
                print(f"\r  {i}/{len(todo)} checked, {len(positives)} black, "
                      f"{len(negatives)} colored", end="", flush=True)
    print()

    if not positives:
        raise SystemExit("No black balloons found. Try --dark-v 110 or --train for more photos.")

    negatives = negatives[:int(len(positives) * args.negatives)]
    items = positives + negatives
    random.Random(1).shuffle(items)
    n_val = max(1, int(len(items) * args.val_frac))

    for sub in ("images/train", "images/val", "labels/train", "labels/val"):
        os.makedirs(os.path.join(args.out, sub), exist_ok=True)
    with open(os.path.join(args.out, "sources.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["file", "split", "openimages_split", "image_id", "kind"])
        for k, (split, iid, kind, keep, img) in enumerate(items):
            part = "val" if k < n_val else "train"
            name = f"oi_{iid}"
            cv2.imwrite(os.path.join(args.out, "images", part, name + ".jpg"), img,
                        [cv2.IMWRITE_JPEG_QUALITY, 90])
            with open(os.path.join(args.out, "labels", part, name + ".txt"), "w") as lf:
                lf.write("\n".join(yolo_lines(keep)) + ("\n" if keep else ""))
            w.writerow([name + ".jpg", part, split, iid, kind])

    with open(os.path.join(args.out, "data.yaml"), "w") as f:
        f.write(f"path: {os.path.abspath(args.out)}\n"
                "train: images/train\nval: images/val\n"
                "names:\n  0: black_balloon\n")

    make_preview([(img, keep) for (_, _, _, keep, img) in positives],
                 os.path.join(args.out, "preview.jpg"))

    print(f"\nSaved {len(positives)} black-balloon photos and {len(negatives)} colored-balloon "
          f"photos (no labels) to {os.path.abspath(args.out)}")
    print(f"  train: {len(items) - n_val}   val: {n_val}   skipped/failed: {failed}")
    print("  Open preview.jpg to check the boxes look right.")


if __name__ == "__main__":
    sys.exit(main())
