# 6. Training a black-balloon model (YOLOv8)

The color-and-shape detector (Phase 1) struggles with small, far-away balloons,
glossy shine, and dark blankets. A trained model learns what a black balloon
actually looks like. This is the same approach commercial turret kits use.

Datasets and model files are big, so `datasets/` and `runs/` are kept out of git.

## Step 1: Download labeled black-balloon photos (Open Images)

Google's **Open Images** dataset has thousands of real photos with boxes already
drawn around balloons. This script downloads them, keeps only the **dark/black**
ones, and saves them ready for training:

```
cd ~/Desktop/laser-turret && source .venv/bin/activate
python tools/download_balloons.py
```

- Quick start uses the smaller validation + test sets. For many more photos add
  `--train` (downloads a ~1.2 GB label file first).
- It also keeps some red/blue/colored balloon photos with **no** label, so the
  model learns those are not targets.
- Open `datasets/openimages_black_balloons/preview.jpg` and check that the green boxes
  are on black balloons. If gray or navy balloons sneak in, rerun with `--dark-v 70`;
  if too few are found, try `--dark-v 110`.

Licenses: boxes CC BY 4.0, photos CC BY 2.0. Fine for a personal project.

**Why not iStock / Getty / stock sites?** They're licensed and watermarked, iStock's
pages ask not to be used for AI, and the photos have no boxes, so each would need
labeling by hand. They're also mostly studio shots, not what your webcam sees.
Unsplash and Pexels are free but also unlabeled. Open Images is free and labeled.

## Step 2: Capture your own photos (most important)

Photos from **your** webcam, in **your** room, of the balloon you'll actually use
make the biggest difference.

```
python tools/capture_dataset.py
```

Press `r` and slowly move the balloon around: near and far, every corner of the frame,
lamp on and off, against the wall, blinds and bed, partly hidden. Take about 10%
with no balloon at all. Aim for 200-400 photos. They go to `datasets/my_captures/`.

## Step 3: Label your photos

Your own photos need boxes drawn on them. The easiest tool is **Roboflow** (free, in
the browser):

1. Make a free account at roboflow.com and create an Object Detection project.
   Name the class `black_balloon`, exactly the same as the downloaded set.
2. Upload `datasets/my_captures/`.
3. Draw a box around the balloon in each photo. Use its auto-label assist to speed
   this up. Photos with no balloon: mark as "null" (no boxes).
4. Export in **YOLOv8** format and unzip it into `datasets/my_balloons/`.

## Step 4: Train

Coming next session: a separate Python 3.12 environment for YOLO (PyTorch may not
support Python 3.15 yet), a script that merges both datasets, and training on the
Mac's built-in GPU (`device=mps`) or free Google Colab.

## Step 5: Use it in the turret

Coming next session: `vision/yolo_detector.py` and a switch in `vision/config.py`.
The standard pretrained YOLOv8 model will also take over **person detection**,
which is far more reliable than the current face/body detectors.
