"""Main loop: camera in, overlay on screen, commands out to the Arduino."""

import argparse
import time

import cv2

from . import config as cfg
from . import hud
from .tracker import Tracker

try:
    import serial
except ImportError:
    serial = None


def parse_args():
    p = argparse.ArgumentParser(description="Black-balloon laser turret vision")
    p.add_argument("--port", help="Arduino serial port, e.g. /dev/cu.usbmodem1101")
    p.add_argument("--no-serial", action="store_true", help="dry run, no Arduino")
    p.add_argument("--camera", type=int, default=cfg.CAMERA_INDEX,
                   help=f"camera index (default {cfg.CAMERA_INDEX} = the USB webcam; built-in is usually 0)")
    p.add_argument("--list-cameras", action="store_true", help="show which camera numbers work, then quit")
    p.add_argument("--gain", type=float, default=0.03, help="degrees moved per pixel of error")
    p.add_argument("--invert-pan", action="store_true", help="flip tracking direction (only if it turns away from the balloon)")
    p.add_argument("--invert-tilt", action="store_true", help="flip tracking direction (only if it tilts away from the balloon)")
    return p.parse_args()


def list_cameras():
    """Try camera numbers 0-4 and say which ones open."""
    for i in range(5):
        cap = cv2.VideoCapture(i)
        ok, frame = cap.read() if cap.isOpened() else (False, None)
        if ok:
            print(f"camera {i}: works, {frame.shape[1]} x {frame.shape[0]}")
        else:
            print(f"camera {i}: nothing")
        cap.release()
    print("The USB webcam is usually the highest working number. Use it with --camera N,")
    print("or set CAMERA_INDEX in vision/config.py.")


def main():
    args = parse_args()
    if args.list_cameras:
        list_cameras()
        return

    ser = None
    if not args.no_serial:
        if serial is None:
            raise SystemExit("pyserial not installed. Run: pip install pyserial")
        if not args.port:
            raise SystemExit("Give --port (see: ls /dev/cu.usbmodem*) or use --no-serial")
        ser = serial.Serial(args.port, 115200, timeout=0.01)
        time.sleep(2.0)  # board resets when the port opens

    cap = cv2.VideoCapture(args.camera)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, cfg.FRAME_W)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, cfg.FRAME_H)
    cap.set(cv2.CAP_PROP_FPS, 30)
    if not cap.isOpened():
        raise SystemExit(f"Could not open camera {args.camera}. Run --list-cameras, and check macOS "
                         "camera permission for Terminal (or VS Code).")

    tracker = Tracker(args.gain, args.invert_pan, args.invert_tilt)
    cv2.namedWindow("turret")
    cv2.createTrackbar("V max (black)", "turret", cfg.DARK_V_MAX, 255, lambda v: None)
    show_mask = False
    last_warning_t = 0.0

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                print("Camera read failed")
                break

            tracker.vmax = cv2.getTrackbarPos("V max (black)", "turret")
            res = tracker.step(frame)
            hud.draw(frame, tracker, res)

            # Beep and print a warning in the terminal, at most once every 2 s.
            if res["too_close"] and time.monotonic() - last_warning_t > 2.0:
                print("\aWARNING: human too close to the balloon - laser blocked", flush=True)
                last_warning_t = time.monotonic()

            if ser:
                ser.write(f"{int(tracker.pan)},{int(tracker.tilt)},{int(res['laser_on'])}\n".encode())

            cv2.imshow("turret", frame)
            if show_mask:
                cv2.imshow("mask", res["mask"])

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            elif key == ord("a"):
                tracker.armed = not tracker.armed
            elif key == ord("s"):
                tracker.search = not tracker.search
                print("searching", "on" if tracker.search else "off")
            elif key == ord("m"):
                show_mask = not show_mask
                if not show_mask:
                    cv2.destroyWindow("mask")
    finally:
        if ser:
            try:
                ser.write(f"{int(tracker.pan)},{int(tracker.tilt)},0\n".encode())  # laser off
                ser.close()
            except Exception:
                pass
        cap.release()
        cv2.destroyAllWindows()
