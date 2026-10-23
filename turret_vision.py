"""
turret_vision.py - track a black balloon with a webcam and aim a pan/tilt turret.
Also watches for people: if a person is in view, the laser is forced OFF.

Assumes the camera is mounted ON the turret (moves with it) and points the
same way as the laser, so the goal is to keep the balloon at the image center.

Usage:
    python turret_vision.py --no-serial                 # dry run, no Arduino
    python turret_vision.py --port /dev/cu.usbmodemXXXX # with the Arduino
    python turret_vision.py --no-serial --camera 1      # USB webcam

Find your port with:  ls /dev/cu.usbmodem*

Keys (click the video window first):
    m  show / hide the mask window (white = what counts as "black")
    a  arm / disarm laser (starts DISARMED)
    q  quit (laser is turned off on exit)
"""

import argparse
import math
import time

import cv2
import numpy as np

try:
    import serial
except ImportError:
    serial = None

# ---- Tunables (edit these) --------------------------------------------------
DARK_V_MAX = 60          # brightness (0-255) at or below this counts as "black"
                         #   too much background detected -> lower it (try 40)
                         #   balloon not detected         -> raise it (try 80)
MIN_AREA = 1500          # smallest blob (pixels) to consider; raise to ignore specks
MIN_CIRCULARITY = 0.55   # 1.0 = perfect circle; lower it if the balloon is missed
PAN_MIN, PAN_MAX = 20, 160      # servo angle limits (degrees)
TILT_MIN, TILT_MAX = 50, 130
DEADZONE_PX = 12         # ignore tiny errors so the turret doesn't jitter
LOCK_PX = 30             # target must be this close to center to fire
FRAME_W, FRAME_H = 640, 480
PERSON_EVERY_N = 3       # run the (slow) person detector every N frames
# -----------------------------------------------------------------------------

YELLOW = (0, 255, 255)
RED = (0, 0, 255)


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--port", help="Arduino serial port, e.g. /dev/cu.usbmodem1101")
    p.add_argument("--no-serial", action="store_true", help="dry run, no Arduino")
    p.add_argument("--camera", type=int, default=0, help="camera index (USB webcam: 1)")
    p.add_argument("--gain", type=float, default=0.03, help="degrees moved per pixel of error")
    p.add_argument("--invert-pan", action="store_true", help="flip pan direction")
    p.add_argument("--invert-tilt", action="store_true", help="flip tilt direction")
    return p.parse_args()


def find_balloon(frame, vmax):
    """Return ((cx, cy, radius), mask); the first is None if nothing found."""
    blur = cv2.GaussianBlur(frame, (11, 11), 0)
    hsv = cv2.cvtColor(blur, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, (0, 0, 0), (179, 255, vmax))
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=2)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    best, best_area = None, 0
    for c in contours:
        area = cv2.contourArea(c)
        if area < MIN_AREA:
            continue
        perim = cv2.arcLength(c, True)
        if perim == 0:
            continue
        circularity = 4 * math.pi * area / (perim * perim)
        if circularity < MIN_CIRCULARITY:
            continue
        if area > best_area:
            (x, y), r = cv2.minEnclosingCircle(c)
            best, best_area = (int(x), int(y), int(r)), area
    return best, mask


def find_people(hog, frame):
    """Return a list of (x, y, w, h) boxes in full-frame coordinates."""
    scale = 400.0 / frame.shape[1]
    small = cv2.resize(frame, None, fx=scale, fy=scale)
    rects, _ = hog.detectMultiScale(small, winStride=(8, 8), padding=(8, 8), scale=1.05)
    return [(int(x / scale), int(y / scale), int(w / scale), int(h / scale))
            for (x, y, w, h) in rects]


def main():
    args = parse_args()

    ser = None
    if not args.no_serial:
        if serial is None:
            raise SystemExit("pyserial not installed. Run: pip install pyserial")
        if not args.port:
            raise SystemExit("Give --port (see: ls /dev/cu.usbmodem*) or use --no-serial")
        ser = serial.Serial(args.port, 115200, timeout=0.01)
        time.sleep(2.0)  # board resets when the port opens

    cap = cv2.VideoCapture(args.camera)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_W)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_H)
    if not cap.isOpened():
        raise SystemExit("Could not open camera. Try --camera 1, and check macOS camera permission for Terminal.")

    hog = cv2.HOGDescriptor()
    hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())

    cv2.namedWindow("turret")
    cv2.createTrackbar("V max (black)", "turret", DARK_V_MAX, 255, lambda v: None)

    pan, tilt = 90.0, 90.0
    armed = False
    show_mask = False
    people = []
    frame_i = 0
    pan_dir = 1 if args.invert_pan else -1
    tilt_dir = -1 if args.invert_tilt else 1

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                print("Camera read failed")
                break
            h, w = frame.shape[:2]
            cx0, cy0 = w // 2, h // 2

            vmax = cv2.getTrackbarPos("V max (black)", "turret")
            found, mask = find_balloon(frame, vmax)

            if frame_i % PERSON_EVERY_N == 0:
                people = find_people(hog, frame)
            frame_i += 1
            person_in_view = len(people) > 0

            locked = False
            if found:
                x, y, r = found
                err_x, err_y = x - cx0, y - cy0
                if abs(err_x) > DEADZONE_PX:
                    pan += pan_dir * args.gain * err_x
                if abs(err_y) > DEADZONE_PX:
                    tilt += tilt_dir * args.gain * err_y
                pan = max(PAN_MIN, min(PAN_MAX, pan))
                tilt = max(TILT_MIN, min(TILT_MAX, tilt))
                locked = abs(err_x) < LOCK_PX and abs(err_y) < LOCK_PX

                cv2.circle(frame, (x, y), r, YELLOW, 2)   # yellow circle
                cv2.circle(frame, (x, y), 5, RED, -1)     # red dot at center

            # Laser fires only when armed, locked on, and NO person in view.
            laser_on = 1 if (armed and locked and not person_in_view) else 0

            if ser:
                ser.write(f"{int(pan)},{int(tilt)},{laser_on}\n".encode())

            # HUD
            for (px, py, pw, ph) in people:
                cv2.rectangle(frame, (px, py), (px + pw, py + ph), RED, 2)
            if person_in_view:
                cv2.putText(frame, "PERSON IN VIEW", (10, 80),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, RED, 2)

            cv2.drawMarker(frame, (cx0, cy0), (255, 255, 255), cv2.MARKER_CROSS, 20, 1)
            status = "LOCKED" if locked else ("TRACKING" if found else "NO TARGET")
            cv2.putText(frame, f"{status}  pan={int(pan)} tilt={int(tilt)}",
                        (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            arm_txt = "LASER ARMED" if armed else "laser disarmed"
            arm_col = RED if armed else (180, 180, 180)
            cv2.putText(frame, arm_txt, (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.6, arm_col, 2)

            cv2.imshow("turret", frame)
            if show_mask:
                cv2.imshow("mask", mask)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            elif key == ord("a"):
                armed = not armed
            elif key == ord("m"):
                show_mask = not show_mask
                if not show_mask:
                    cv2.destroyWindow("mask")
    finally:
        if ser:
            try:
                ser.write(f"{int(pan)},{int(tilt)},0\n".encode())  # laser off
                ser.close()
            except Exception:
                pass
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
