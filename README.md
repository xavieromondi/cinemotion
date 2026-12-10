# CineMotion

**Open Source Cinematic Robotics — Engineering the art of movement.**

CineMotion is a modular cinematic motion-control project for hobbyists, independent filmmakers, makers and robotics enthusiasts everywhere. Its goal is to make programmable camera movement accessible without expensive commercial cinema robots.

## Mission and vision

**Mission:** Democratizing cinematic robotics.

**Vision:** Making programmable cinematography accessible to anyone with a camera, a computer and curiosity.

**Audience:** Independent filmmakers, hobbyists, robotics enthusiasts, engineering and cinematography students, and makers.

## ArtMotion Engine — from artistic intention to motion

Choose Linear, Circular, Radial, Flowing, Rhythmic, Progressive, Zigzag or Random in Studio. ArtMotion generates bounded four-axis preview trajectories, displays axis curves and exports the selected movement and repeatable random seed.

Artistic intention → Studio → ArtMotion Engine → Sim → future Core + Hardware.

The movement styles are artistic approximations within the rig's degrees of freedom. Circular is a coordinated arc, not a full orbit; radial requires rail alignment with the subject. No physical execution or collision validation is implemented. See [ArtMotion](docs/artmotion.md).

## What can you do with CineMotion today?

- Experiment with four camera axes: slide, pan, tilt and jib.
- Preview coordinated camera movements in a browser-based 2D simulator.
- Customize start and end poses, shot duration and smooth motion trajectories.
- Play, pause and scrub through shots, then export configurations as JSON.
- Explore five cinematic presets: landscape reveal, automotive sweep, parallax study, hero ascent and farewell.
- Experiment with local webcam face detection and framing-error calculations using OpenCV.
- Explore ESP32 serial diagnostics and plan a modular physical camera rig.

No hardware purchase is needed to start experimenting with the simulator.

## Quick start

```bash
git clone https://github.com/xavieromondi/cinemotion.git
cd cinemotion
python3 -m http.server 8085 --bind 127.0.0.1
```

Open [CineMotion Studio](http://localhost:8085/frontend/) in your browser. Select a preset, adjust the axes and click Play preview. Python 3 and a modern browser are sufficient.

## Project modules

| Module | Purpose | Status |
| --- | --- | --- |
| [Studio](frontend/) | Browser-based shot design | Prototype |
| [Sim](simulator/) | Conceptual 2D motion preview | Prototype |
| [Engine](backend/) | Smooth trajectory mathematics | Implemented |
| [Library](presets/) | Reusable cinematic shot presets | Five presets |
| [Core](firmware/) | ESP32 serial diagnostics | Scaffold |
| [Vision](vision/) | Webcam face detection and framing | Prototype |
| [Hardware](hardware/) | Mechanical planning and component selection | Design stage |

## Try CineMotion Vision

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r vision/requirements.txt
python -m vision.preview
```

Requires a webcam, graphical desktop and compatible OpenCV installation. Press Q to quit. The preview does not record video or control motors. Face selection is per-frame, not persistent subject tracking.

## Test the trajectory and framing mathematics

```bash
python3 -m unittest discover -s tests -v
```

## Where the project is going

The long-term vision is a low-cost modular slider, pan/tilt head and separately engineered jib, controlled by ESP32 firmware and a host computer such as a Raspberry Pi. Planned software includes a 3D virtual film set, multi-keyframe timeline, repeatable automated shots, expanded artistic movement presets and subject tracking.

See the [architecture](docs/architecture.md), [roadmap](docs/roadmap.md), [hardware design](hardware/design.md) and [contribution guide](CONTRIBUTING.md).

## Safety and project status

CineMotion is an early simulation-first prototype. Physical motor control is disabled. Simulation limits are not hardware limits, and the simulator does not validate collisions or structural loads. Physical builds require engineering review, load-rated supports, verified homing and limits, independent emergency stop, mechanical stops and a fail-safe jib brake.

## License

Licensed under the [Apache License 2.0](LICENSE). Third-party dependencies retain their own licenses.

**Beautiful cinematography should not be limited by the cost of equipment.**
