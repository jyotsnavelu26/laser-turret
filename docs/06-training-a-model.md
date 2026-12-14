# 6. Training a black-balloon model (YOLOv8)

The color-and-shape detector (Phase 1) struggles with small, far-away balloons,
glossy shine, and dark blankets. A trained model learns what a black balloon
actually looks like. This is the same approach commercial turret kits use.

The model is an **object detector** (YOLOv8): it looks at a picture and draws a box
around each black balloon. It is a different kind of AI from a chatbot (LLM), and it
is trained on labeled pictures: a folder of images plus, for each one, a text file
saying where the balloons are. That folder is the "dataset".

Datasets and model files are big, so `datasets/` and `runs/` are kept out of git.

## Step 1: Make the starter dataset (drawn black balloons)

`tools/make_synthetic_balloons.py` draws latex party balloons (teardrop shape, knot,
string, shine) into room scenes and labels them automatically:

- **Black** balloons (glossy, satin, matte) are labeled `black_balloon`.
- White, gray, silver and colored balloons, and dark round objects (vases, lamps),
  get **no** label, so the model learns that only black balloons count.
- About a quarter of the images look like a dim room, and some have a hand on the
  balloon.

A first set is in `datasets/synthetic_black_balloons/`: 2,000 training and
300 validation images (about 100 MB), with `data.yaml` ready for the trainer. (On a fresh
clone from GitHub it isn't there yet: run `python tools/make_synthetic_balloons.py`.) Open
`preview.jpg` in that folder and check that the green boxes are on black balloons only.

![Sample of the synthetic dataset](images/synthetic-dataset-preview.jpg)

That first set uses drawn rooms. It gets much better with **your** room behind the
balloons:

```
cd ~/Developer/laser-turret && source .venv/bin/activate
python tools/capture_dataset.py --out datasets/backgrounds    # 50-100 photos, NO balloon in view
python tools/make_synthetic_balloons.py                       # makes the dataset again
```

Take the background photos with the lights on and with only a lamp on, from the spot
where the turret's camera will sit. Options: `--train 5000` for more images,
`--dim 0.4` for more dim-room images.

`datasets/` is not in git, so on another computer just run the script again.

Drawn balloons are a starting point. A model trained only on them can miss real
balloons, which is why Step 2 matters most.

**Why not photos from iStock / Getty / stock sites?** They're licensed and watermarked,
iStock's pages ask not to be used for AI, and the photos have no boxes, so each would
need labeling by hand. They're also mostly studio shots, not what your webcam sees.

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
   Name the class `black_balloon`, exactly the same as the drawn set.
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
which is far more reliable than the current face/body detectors (they sometimes
mistake the balloon itself for a person).
