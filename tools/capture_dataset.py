"""
Save webcam photos for training. Your own photos matter most: same camera,
same room, same balloon the turret will actually see.

Run from the project folder:
    python tools/capture_dataset.py              # built-in camera
    python tools/capture_dataset.py --camera 1   # USB webcam

Keys (click the video window first):
    space  save one photo
    r      start / stop auto-saving (one photo every 0.5 s); move the balloon around
    q      quit

Photos go to datasets/my_captures/. Aim for 200-400: near and far, every part
of the frame, lamp on and off, against the wall, blinds and bed, partly hidden,
plus ~10% with NO balloon at all.
"""

import argparse
import os
import time

import cv2

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--camera", type=int, default=0)
    p.add_argument("--every", type=float, default=0.5, help="seconds between auto-saves")
    p.add_argument("--out", default=os.path.join(ROOT, "datasets", "my_captures"))
    args = p.parse_args()

    os.makedirs(args.out, exist_ok=True)
    cap = cv2.VideoCapture(args.camera)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    if not cap.isOpened():
        raise SystemExit("Could not open camera. Try --camera 1, and check camera permission.")

    auto, last = False, 0.0
    count = len([f for f in os.listdir(args.out) if f.endswith(".jpg")])   # photos already there
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                print("Camera read failed")
                break
            now = time.monotonic()
            save = auto and now - last >= args.every
            key = cv2.waitKey(1) & 0xFF
            if key == ord(" "):
                save = True
            elif key == ord("r"):
                auto = not auto
            elif key == ord("q"):
                break

            if save:
                name = time.strftime("%Y%m%d-%H%M%S") + f"-{count:04d}.jpg"
                cv2.imwrite(os.path.join(args.out, name), frame)   # saved without overlay
                count += 1
                last = now

            view = frame.copy()
            cv2.putText(view, f"saved: {count}   {'AUTO (r to stop)' if auto else 'space = save, r = auto'}",
                        (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255) if auto else (255, 255, 255), 2)
            cv2.imshow("capture", view)
    finally:
        cap.release()
        cv2.destroyAllWindows()
    print(f"{count} photos in {os.path.abspath(args.out)}")


if __name__ == "__main__":
    main()
