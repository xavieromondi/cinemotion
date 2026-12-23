"""CMCP v1 in-memory rehearsal. No device access or hardware mode."""
import json
import re
import secrets
import select
import sys
import time
import zlib

# Synthetic only: low, high, speed, acceleration, jerk, reserved margin
LIMITS = {
    "slide_um": (0, 900000, 300000, 600000, 3000000, 10000),
    "pan_mdeg": (-90000, 90000, 60000, 120000, 600000, 2000),
    "tilt_mdeg": (-45000, 45000, 30000, 60000, 300000, 2000),
}


def frame(obj):
    b = json.dumps(obj, separators=(",", ":"), allow_nan=False).encode()
    return b + f"*{zlib.crc32(b):08X}\n".encode()


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError
    return dict(pairs)


def decode(raw):
    if len(raw) > 512 or not re.fullmatch(rb'[^\r\n]+\*[0-9A-F]{8}\n', raw):
        raise ValueError
    b = raw[:-10]
    if zlib.crc32(b) != int(raw[-9:-1], 16):
        raise ValueError
    m = json.loads(b.decode(), object_pairs_hook=unique)
    if (type(m) != dict or set(m) != {"v","seq","session","cmd","data"}
            or type(m["v"]) != int or type(m["seq"]) != int
            or not 0 <= m["seq"] < 2**31 or type(m["data"]) != dict
            or type(m["session"]) != str or type(m["cmd"]) != str):
        raise ValueError
    return m


def check(points, pose):
    if len(points) < 2 or points[0][0] != 0:
        return "E005"
    if points[0][1] != pose:
        return "START_MISMATCH"
    for i, (t, p) in enumerate(points):
        for j, (lo, hi, v, a, jerk, margin) in enumerate(LIMITS.values()):
            if not lo + margin <= p[j] <= hi - margin:
                return "E006"
            if i:
                last, q = points[i-1]
                dt = t - last
                if dt <= 0:
                    return "E005"
                d = abs(p[j] - q[j])
                # Exact peak speed and conservative acceleration bound (6 > 10/sqrt(3)).
                if (15*d*1000 > 8*v*dt or 6*d*10**6 > a*dt**2
                        or 60*d*10**9 > jerk*dt**3):
                    return "E007"


class Controller:
    def __init__(self, clock=lambda: time.monotonic_ns() // 1000000):
        self.clock = clock
        self.pose = (10000, 0, 0)
        self.session = ""
        self.seq = 0
        self.previous = self.cached = None
        self.state = "LOCKED"
        self.points = []
        self.fault = self.beat = None
        self.released = True
        self.calibrated = self.homed = True

    def clear(self, state="IDLE"):
        self.points = []
        self.beat = None
        self.state = state

    def trip(self, code):
        self.clear("ESTOPPED" if code == "E009" else "FAULT")
        self.fault = code
        self.previous = None

    def tick(self):
        now = self.clock()
        if self.fault:
            return
        if self.state in ("ARMED", "RUNNING"):
            if not self.calibrated or not self.homed:
                return self.trip("E010" if not self.calibrated else "E011")
            if now - self.beat >= 500:
                return self.trip("E008")
        if self.state != "RUNNING":
            return
        elapsed = now - self.start
        for (t, p), (end, q) in zip(self.points, self.points[1:]):
            if elapsed < end:
                u = (elapsed-t)/(end-t)
                s = u**3*(10-15*u+6*u*u)
                self.pose = tuple(round(x+(y-x)*s) for x,y in zip(p,q))
                return
        self.pose = self.points[-1][1]
        self.clear()

    def reply(self, seq, error=None, limits=False):
        out = dict(v=1, session=self.session, seq=seq,
                   type="NACK" if error else "ACK", error=error,
                   state=self.state, fault=self.fault, physical_motion=False,
                   pose=self.pose, buffered=len(self.points),
                   warning=self.beat is not None and self.clock()-self.beat >= 300)
        if limits:
            out["limits"] = LIMITS
        return frame(out)

    def receive(self, raw):
        self.tick()
        try:
            m = decode(raw)
        except (ValueError, RecursionError):
            return self.reply(None, "E001")
        n, c, data = m["seq"], m["cmd"], m["data"]
        if m["v"] != 1:
            return self.reply(n, "E002")
        if c == "ESTOP" and not data:
            self.released = False
            self.trip("E009")
            return self.reply(n)
        if raw == self.previous:
            return self.cached
        if c == "HELLO" and n == 0 and m["session"] == "" and not data:
            if self.state in ("ARMED", "RUNNING"):
                self.trip("SESSION_LOST")
            if not self.fault:
                self.clear()
            self.session = secrets.token_hex(8)
        elif not self.session or m["session"] != self.session or n != self.seq+1:
            return self.reply(n, "E003")
        else:
            error = self.execute(c, data)
            if error and c == "QUEUE_POINT" and self.state == "BUFFERING":
                self.clear()
            self.seq, self.previous = n, raw
            self.cached = self.reply(n, error, c == "GET_LIMITS" and not error)
            return self.cached
        self.seq, self.previous, self.cached = 0, raw, self.reply(0)
        return self.cached

    def execute(self, c, data):
        if c != "QUEUE_POINT" and data:
            return "E001"
        if c in ("STATUS", "PING", "GET_LIMITS"):
            return
        if c == "RESET_FAULT" and self.fault and self.released and self.homed and self.calibrated:
            self.fault = None
            self.clear("LOCKED")
            return
        if self.fault or self.state == "LOCKED":
            return "E014"
        if c in ("STOP", "DISARM") or (c == "PAUSE" and self.state == "RUNNING"):
            self.clear()
        elif c == "HEARTBEAT":
            self.beat = self.clock()
        elif c == "BEGIN_SHOT" and self.state == "IDLE":
            self.clear("BUFFERING")
        elif c == "QUEUE_POINT" and self.state == "BUFFERING":
            if set(data) != {"t_ms", *LIMITS} or any(type(x) != int for x in data.values()):
                return "E001"
            if len(self.points) >= 64:
                self.clear()
                return "E004"
            t = data["t_ms"]
            if not 0 <= t <= 120000 or (t <= self.points[-1][0] if self.points else t != 0):
                return "E005"
            self.points.append((t, tuple(data[k] for k in LIMITS)))
        elif c == "VALIDATE" and self.state == "BUFFERING":
            error = check(self.points, self.pose)
            if error:
                self.clear()
                return error
            self.points = tuple(self.points)
            self.state = "READY"
        elif (c, self.state) in (("ARM","READY"), ("START","ARMED")):
            if not self.calibrated or not self.homed:
                return "E010" if not self.calibrated else "E011"
            if self.beat is None or self.clock()-self.beat >= 300:
                return "E008"
            self.state = "ARMED" if c == "ARM" else "RUNNING"
            self.start = self.clock()
        else:
            return "E014"


def serve():
    controller = Controller()
    buf = bytearray()
    while True:
        controller.tick()
        if not select.select([sys.stdin], [], [], .02)[0]:
            continue
        chunk = sys.stdin.buffer.read1(4096)
        if not chunk:
            return
        for byte in chunk:
            if len(buf) < 513:
                buf.append(byte)
            if byte == 10:
                sys.stdout.buffer.write(controller.receive(bytes(buf)))
                sys.stdout.buffer.flush()
                buf.clear()



def demo():
    now = 0
    c = Controller(lambda: now)

    def send(cmd, **data):
        raw = frame(dict(v=1, session=c.session, seq=0 if cmd=="HELLO" else c.seq+1,
                         cmd=cmd, data=data))
        response = json.loads(c.receive(raw)[:-10])
        if response["error"]:
            raise RuntimeError(response)
        if cmd != "HEARTBEAT" or now % 500 == 0:
            print(f"{now:4} ms  {cmd:12} {c.state:10} {c.pose}")

    send("HELLO")
    send("BEGIN_SHOT")
    send("QUEUE_POINT", t_ms=0, slide_um=10000, pan_mdeg=0, tilt_mdeg=0)
    send("QUEUE_POINT", t_ms=2000, slide_um=110000, pan_mdeg=12000, tilt_mdeg=-4000)
    for cmd in ("VALIDATE", "HEARTBEAT", "ARM", "START"):
        send(cmd)
    for now in range(100, 2001, 100):
        send("HEARTBEAT")


if __name__ == "__main__":
    demo() if sys.argv[1:] == ["--demo"] else serve()
