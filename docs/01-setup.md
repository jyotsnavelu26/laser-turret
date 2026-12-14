# 1. Setup

One-time setup on a Mac (Apple Silicon).

## Homebrew

Install Homebrew from https://brew.sh. When it finishes, it prints **Next steps**:
add it to your PATH, or `brew` will say "command not found".

```
echo >> ~/.zprofile
echo 'eval "$(/opt/homebrew/bin/brew shellenv zsh)"' >> ~/.zprofile
eval "$(/opt/homebrew/bin/brew shellenv zsh)"
brew --version
```

Then:

```
brew install python@3.11 git
```

## Project environment

The project lives in `~/Developer/laser-turret`.
Keep it out of Desktop and Documents if those sync to iCloud: iCloud can swap git's files for
cloud-only copies, which breaks the repo.

```
cd ~/Developer/laser-turret
conda deactivate                 # only if your prompt shows (base)
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -c "import cv2, numpy, serial; print('all good')"
```

Notes:
- `requirements.txt` pins `opencv-python==4.11.0.86`. Newer builds were missing a
  library (`libaom`) on Apple Silicon. Don't run `pip install --upgrade opencv-python`.
- If you ever **move the project folder**, the `.venv` breaks. Delete it and
  recreate it with the commands above.
- To stop conda's `(base)` from taking over every new Terminal:
  `conda config --set auto_activate_base false`

## Every time you work on the project

```
cd ~/Developer/laser-turret && source .venv/bin/activate
```

`which python` should end in `laser-turret/.venv/bin/python`.

## VS Code

Open the folder with **File → Open Folder → laser-turret**. Install the recommended
Python extensions when VS Code asks. The project's `.venv` is selected automatically,
and the **Run and Debug** panel has buttons for each way to run the turret.

The first time you run from VS Code, macOS asks for camera permission for **Visual
Studio Code** (separate from Terminal's). Allow it in System Settings → Privacy &
Security → Camera, then fully quit and reopen VS Code.

## Camera permission (Terminal)

System Settings → Privacy & Security → Camera → turn on **Terminal**, then quit
Terminal with Cmd+Q and reopen it.

## Git

```
git config --global user.name "Jyotsna Velu"
git config --global user.email "you@example.com"
```

Commit after each phase:

```
git add -A && git commit -m "Phase N: what changed"
```
