# CineMotion

**Open Source Cinematic Robotics** — Engineering the art of movement.

A modular, affordable camera motion-control platform for independent filmmakers. Developed in Kenya.

## Status
Simulation-first prototype (v0.1). No physical motor control is enabled or validated.

## Quick start
```sh
python3 -m http.server 8000
```
Open http://localhost:8000/frontend/ in your browser. Choose a shot, edit keyframes and preview motion.

Run trajectory tests: `python3 -m unittest discover -s tests`.

## Architecture
Slide (cm), pan, tilt and jib (degrees). Browser simulator; Python reference trajectory engine; future Raspberry Pi host and ESP32 real-time controller. See docs/architecture.md and mechanical/README.md.

## Safety
Never execute simulated trajectories on hardware without engineering review, load-rated supports, homing, verified limits, collision checks, independent emergency stop and a fail-safe jib brake. Keep people outside the movement envelope.

## Roadmap
Simulation → single-axis bench test → slider → pan/tilt → separately engineered jib → calibrated synchronized motion → vision tracking.

License: pending maintainer selection; no reuse license granted yet.
