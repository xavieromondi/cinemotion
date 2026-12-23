"""Loopback-only Studio bridge for independent, short-lived CMCP rehearsals."""
import json
import secrets
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock, Thread

from .virtual_controller import Controller, frame

ROOT = Path(__file__).resolve().parents[1]
ADDRESS = ("127.0.0.1", 8085)
ASSETS = {
    "/": ("frontend/index.html", "text/html"),
    "/frontend/": ("frontend/index.html", "text/html"),
    "/frontend/index.html": ("frontend/index.html", "text/html"),
    "/frontend/app.js": ("frontend/app.js", "text/javascript"),
    "/frontend/style.css": ("frontend/style.css", "text/css"),
    "/frontend/artmotion.mjs": ("frontend/artmotion.mjs", "text/javascript"),
    "/presets/shots.json": ("presets/shots.json", "application/json"),
}


class Shot:
    def __init__(self, config):
        if config.get("movement") not in ("flowing", "radial"):
            raise ValueError("Select Flowing or Radial.")
        a, b, seconds = config["start"], config["end"], config["duration"]
        for p in (a,b):
            if (type(p) != list or len(p) != 4 or any(type(x) != int for x in p)
                    or not -20 <= p[3] <= 70):
                raise ValueError("Use whole centimetres and degrees within Studio limits.")
        if a[3] != b[3]:
            raise ValueError("Keep the jib fixed for CMCP.")
        if type(seconds) != int or not 1 <= seconds <= 120:
            raise ValueError("Use 1–120 whole seconds.")
        self.duration = seconds * 1000
        self.token = secrets.token_hex(16)
        self.c = Controller()
        # Spawn a new virtual scene at the supplied pose. Never reposition a device.
        self.c.pose = (a[0]*10000, a[1]*1000, a[2]*1000)
        self.send("HELLO")
        self.send("BEGIN_SHOT")
        for t, p in ((0,a), (self.duration,b)):
            self.send("QUEUE_POINT", t_ms=t, slide_um=p[0]*10000,
                      pan_mdeg=p[1]*1000, tilt_mdeg=p[2]*1000)
        for cmd in ("VALIDATE","HEARTBEAT","ARM","START"):
            self.send(cmd)

    def send(self, cmd, **data):
        c = self.c
        raw = frame(dict(v=1, session=c.session, seq=0 if cmd=="HELLO" else c.seq+1,
                         cmd=cmd, data=data))
        reply = json.loads(c.receive(raw)[:-10])
        if reply["error"]:
            raise ValueError(reply["fault"] or reply["error"])
        return reply

    def status(self, action):
        self.c.tick()
        cmd = {"pulse":"HEARTBEAT", "stop":"STOP", "estop":"ESTOP"}.get(action,"STATUS")
        if self.c.state != "RUNNING":
            cmd = "STATUS"
        r = self.send(cmd)
        return dict(token=self.token, state=r["state"], pose=r["pose"], fault=r["fault"],
                    elapsed=min(self.duration, self.c.clock()-self.c.start))


shots = {}
lock = Lock()


def dispatch(body):
    with lock:
        action = body["action"]
        if action == "start":
            if len(shots) >= 16:
                raise ValueError("Session limit reached. Retry in 30 seconds.")
            shot = Shot(body["config"])
            shots[shot.token] = shot
        else:
            if action not in ("pulse","stop","estop"):
                raise ValueError("Unknown action")
            shot = shots[body["token"]]
        result = shot.status(action)
        if result["state"] != "RUNNING":
            shots.pop(shot.token)
        return result


def supervise():
    while True:
        time.sleep(.02)
        with lock:
            for key, shot in list(shots.items()):
                shot.c.tick()
                if shot.c.state != "RUNNING":
                    if not hasattr(shot, "expiry"):
                        shot.expiry = time.monotonic()+30
                    elif time.monotonic() >= shot.expiry:
                        del shots[key]


class Handler(BaseHTTPRequestHandler):
    def respond(self, data, mime="application/json", code=200):
        self.send_response(code)
        self.send_header("Content-Type", mime+"; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            self.send_response(302)
            self.send_header("Location", "/frontend/")
            self.end_headers()
        elif self.path in ASSETS:
            path, mime = ASSETS[self.path]
            self.respond((ROOT/path).read_bytes(), mime)
        else:
            self.send_error(404)

    def do_POST(self):
        host = self.headers.get("Host")
        if (self.path != "/cmcp" or host not in ("127.0.0.1:8085","localhost:8085")
                or self.headers.get("Origin") != "http://"+host
                or self.headers.get_content_type() != "application/json"):
            return self.send_error(403)
        try:
            size = int(self.headers["Content-Length"])
            if not 0 < size <= 2048:
                raise ValueError("Invalid size")
            body = json.loads(self.rfile.read(size))
            response = dispatch(body)
        except (KeyError, TypeError, AttributeError, RecursionError):
            return self.respond(b'{"error":"Invalid or expired rehearsal"}', code=400)
        except ValueError as e:
            return self.respond(json.dumps(dict(error=str(e))).encode(), code=400)
        self.respond(json.dumps(response).encode())

    def log_message(self, fmt, *args):
        if self.command != "POST":
            super().log_message(fmt, *args)


if __name__ == "__main__":
    server = ThreadingHTTPServer(ADDRESS, Handler)
    Thread(target=supervise, daemon=True).start()
    print("Simulation only • http://127.0.0.1:8085/frontend/")
    server.serve_forever()
