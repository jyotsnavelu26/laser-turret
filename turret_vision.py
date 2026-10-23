"""
Laser turret: track a black balloon and aim a pan/tilt turret.

Run from the project folder:
    python turret_vision.py --no-serial                 # dry run, no Arduino
    python turret_vision.py --port /dev/cu.usbmodemXXXX # with the Arduino
    python turret_vision.py --no-serial --camera 1      # USB webcam

Keys (click the video window first):
    m  show / hide the mask window (white = what counts as "black")
    a  arm / disarm laser (starts DISARMED)
    q  quit (laser is turned off on exit)

Settings: vision/config.py      Guide: docs/
"""

from vision.app import main

if __name__ == "__main__":
    main()
