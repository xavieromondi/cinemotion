# CineMotion Vision
Local webcam face detection and framing-error preview using OpenCV. No video recording, network transmission or motor commands. The largest detected face is selected each frame; this is not persistent identity tracking. Use only with consenting subjects.
From repository root:
```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r vision/requirements.txt
python -m vision.preview
```
Press Q to quit. Optional --camera 1 selects another webcam. Requires a graphical desktop and camera access. If OpenCV wheels are unavailable for your Python version, use a supported Python environment. Future work: persistent target selection, smoothing, calibration, lost-target behavior and simulation integration.
