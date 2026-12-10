# CineMotion

**Open Source Cinematic Robotics** — Engineering the art of movement.

Simulation-first v0.1, developed in Kenya. No physical motor control is enabled.

## Run locally
```sh
python3 -m http.server 8000
```
Open http://localhost:8000/frontend/ to preview and export four-axis shots. Run tests with `python3 -m unittest discover -s tests`.

## Architecture
Browser Studio, Python reference trajectory engine, JSON presets, ESP32 safe scaffold, future Raspberry Pi host. See docs/architecture.md and mechanical/README.md.

## Safety
Simulation limits are not hardware limits. No collision or load validation. Never execute these trajectories on hardware without engineering review, load-rated supports, homing, independent emergency stop, mechanical stops and fail-safe jib brake.

License pending maintainer selection; no reuse license granted yet.
