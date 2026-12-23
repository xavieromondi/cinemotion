# CineMotion Control Protocol 1 • virtual controller

Issue #5 rehearsal only. Python 3.10+ on Linux, standard library only.
From the repository root run

    python3 -m simulator.virtual_controller --demo
    python3 -m unittest discover -s tests -p 'test_cmcp.py' -v

Run without --demo for a binary stdin/stdout line service. No serial ports,
GPIO, drivers or physical commissioning commands exist. Studio is connected
through the in-process bridge described below. Never forward frames to a rig.

## Wire contract

One UTF-8 JSON object, literal *, eight uppercase hex digits of CRC-32/ISO-HDLC
(zlib.crc32 over original JSON bytes), LF. Maximum 512 bytes including LF.
No embedded CR/LF, duplicate keys or extra fields. CRC detects corruption
only. Use locally with a trusted client. Generate the opening line with

    from simulator.virtual_controller import frame
    print(frame(dict(v=1, session="", seq=0, cmd="HELLO", data={})).decode(), end="")

Copy the returned session. Increment seq by one per request through 2147483647.
Use one outstanding request. Retry the last identical line for a cached
receipt, never as a heartbeat. Query STATUS for current state. Invalid frames
(E001), versions (E002) and ordering (E003) are rejected before dispatch.
Dispatched commands consume seq even on rejection. ESTOP is out of band,
requires valid v1 framing and empty data, ignores session and sequence,
and consumes no number. Poll STATUS after any uncertain result.
Responses include type ACK/NACK, error, fault, session, seq, state, pose,
buffered count, warning and physical_motion=false.

## Rehearsal

All commands have empty data except QUEUE_POINT. HELLO opens IDLE from
LOCKED. A new handshake during armed playback latches SESSION_LOST.
PING, STATUS and GET_LIMITS are diagnostic. BEGIN_SHOT opens BUFFERING.
Upload 2–64 points with exactly these integer fields

    {"t_ms":0,"slide_um":10000,"pan_mdeg":0,"tilt_mdeg":0}

Time begins at zero and strictly increases through at most 120000 ms.
First pose must equal current pose. No jib. Abort with STOP on any failed
upload. Overflow E004 or bad timing E005 discards the buffer. VALIDATE
freezes a successful upload as READY. Send HEARTBEAT, ARM then START.
Continue heartbeats every 100 ms. One monotonic clock drives all axes.
STOP, DISARM and running PAUSE discard the shot and freeze the simulated
pose. Completion returns IDLE. No automatic resume.

GET_LIMITS returns low, high, maximum speed, acceleration, jerk and
reserved margin in micrometres or millidegrees and seconds. Synthetic
limits only. Each segment uses 10u³−15u⁴+6u⁵ with normalized time u,
coming to rest at every keyframe. Monotonicity bounds position by
endpoints (E006). For displacement D and duration T, check 1.875D/T,
6D/T² and 60D/T³ against derivative limits (E007). These checks apply
to the ideal continuous curve before display rounding. Use sparse
keyframes, not the planner's dense samples. No implicit slide conversion.

## Faults and boundaries

ARM and START require a heartbeat younger than 300 ms. Warning starts
at 300 ms. At 500 ms in ARMED or RUNNING the next tick latches E008
before accepting late traffic. The CLI polls roughly every 20 ms while
idle. Embedded users must call tick regularly. No real-time guarantees.
Loss of synthetic calibration or home latches E010 or E011 while active.
ESTOP latches E009. Faults flush the buffer. In a test fixture restore
calibrated and homed and set controller.released=True after simulated
E-stop release. There is no wire release command. RESET_FAULT returns
LOCKED, requiring HELLO and a new shot. Illegal transitions return E014.

Physical commissioning remains blocked. A future separate implementation
requires reviewed wiring, independently verified stops, measured axis
calibration, homing, payload and stopping-clearance validation, and a
fail-safe brake for any jib. This model does not simulate braking, inertia,
obstacles, driver feedback or independent safety circuitry.

## Studio

Run `python3 -m simulator.studio` from the repository root instead of the
static server. Open http://127.0.0.1:8085/frontend/ and select a preset.
Choose **Set Flowing + hold jib**, then **Run on controller**. This changes
the movement and jib endpoint in the editor. Radial also works with a
fixed jib. Other styles remain available through Play preview.

Every run creates an isolated controller at the configured start pose.
The same-origin /cmcp bridge converts whole cm to µm and degrees to
millidegrees. The page polls at roughly 80 ms intervals. Keep it in the
foreground since a 500 ms stall ends playback. Stop and simulated E-stop
end the session. A new run creates a fresh scene without resuming a faulted
one. Stop the server with Ctrl+C.
