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
The project is at `~/Desktop/laser-turret`.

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

**Git: "Author identity unknown"**
Set your name and email (see Setup).

**Git: "File exists" / `.lock` errors**
A git command was interrupted. Make sure no git command is running, then delete the
lock it names, e.g. `rm .git/index.lock`.
