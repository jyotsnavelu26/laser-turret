# 5. Troubleshooting

Problems hit so far, and their fixes.

**`zsh: command not found: brew`**
Homebrew isn't on your PATH yet. Run the three PATH lines in [Setup](01-setup.md).

**`zsh: parse error near '\n'`**
A pasted command got cut off at `>>`. Paste it again as one line.

**`ImportError ... Library not loaded: libaom...` when importing cv2**
Broken OpenCV build. `pip install --no-cache-dir --force-reinstall opencv-python==4.11.0.86`

**`ModuleNotFoundError: No module named 'cv2'`**
The wrong Python is running. `which python` must end in `laser-turret/.venv/bin/python`.
If it shows `/opt/miniconda3/...`: `deactivate; conda deactivate; source .venv/bin/activate`.
If the folder was moved, delete `.venv` and recreate it (see Setup).

**`cd: no such file or directory: ~/laser-turret`**
The project is at `~/Developer/laser-turret`.

**`OpenCV: not authorized to capture video`**
Turn on camera access for Terminal (or VS Code) in System Settings → Privacy & Security →
Camera, then quit the app with Cmd+Q and reopen. If it isn't listed: `tccutil reset Camera`.

**Camera glitching or frozen**
1. Press `q` (or Ctrl+C in Terminal) and make sure the green camera light goes off.
2. Quit other apps using the camera (FaceTime, Zoom, browser calls).
3. Lock your iPhone or turn off Continuity Camera, which can take over as camera 0.
4. Restart the camera service: `sudo killall appleh13camerad VDCAssistant AppleCameraAssistant 2>/dev/null`
5. Still stuck: quit and reopen Terminal, or restart the Mac.

**Balloon not detected / wrong thing circled**
See the tuning table in [Phase 1](02-phase1-camera-detection.md#tuning). Press `m` to see the mask.

**"HUMAN TOO CLOSE" or "PERSON IN VIEW" with nobody there**
A red box drawn around the balloon itself means the people detector mistook it for a
head and shoulders; this happens, and the trained model in [step 6](06-training-a-model.md)
replaces that detector. No red box: something skin-colored (wood, cardboard, a beige
wall edge) is next to the balloon. Move the balloon in front of a plain white or gray
background, or lower `KEEP_OUT_SCALE` in `vision/config.py`.

**"TOO DARK - LASER OFF"**
The `scene` number at the bottom of the window is under 50. Turn on a light. Tracking
still works; only firing is blocked.

**Turret turns or tilts away from the balloon**
Do the direction check in [Firmware and wiring](03-firmware-and-wiring.md) and set
`PAN_REVERSED` / `TILT_REVERSED` in the firmware.

**A servo buzzes or hums at the end of its travel**
It is pushing against its end stop. In the firmware, move `SERVO_MIN_US` up or
`SERVO_MAX_US` down by 50 and upload again.

**The wrong camera opens (the Mac's own camera)**
`python turret_vision.py --list-cameras`, then set `CAMERA_INDEX` in `vision/config.py`.

**"AIMED TOO LOW - LASER OFF"**
The head points more than 20° down, where the laser could hit the turret's base or the
table. Raise the balloon.

**The printed tripod thumbscrew won't catch in the webcam**
Use a metal 1/4"-20 x 1/2" bolt or thumbscrew instead.

**Git: "Author identity unknown"**
Set your name and email (see Setup).

**Git: "File exists" / `.lock` errors**
A git command was interrupted. Make sure no git command is running, then delete the
lock it names, e.g. `rm .git/index.lock`.
