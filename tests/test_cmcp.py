import json
import unittest
from simulator.virtual_controller import Controller, frame


class TestCMCP(unittest.TestCase):
    def setUp(self):
        self.now = 0
        self.c = Controller(lambda: self.now)
        self.send("HELLO", seq=0)

    def send(self, cmd, seq=None, **data):
        self.raw = frame(dict(v=1, session=self.c.session,
                              seq=self.c.seq+1 if seq is None else seq, cmd=cmd, data=data))
        return self.read(self.raw)

    def read(self, raw):
        b = self.c.receive(raw)
        self.assertLessEqual(len(b), 512)
        obj = json.loads(b[:-10])
        self.assertEqual(frame(obj), b)
        self.assertFalse(obj["physical_motion"])
        return obj

    def point(self, t, x=10000):
        return self.send("QUEUE_POINT", t_ms=t, slide_um=x, pan_mdeg=0, tilt_mdeg=0)

    def upload(self, x=110000, t=2000):
        self.send("BEGIN_SHOT")
        self.point(0)
        self.point(t, x)
        return self.send("VALIDATE")

    def run_shot(self):
        self.upload()
        self.send("HEARTBEAT")
        self.send("ARM")
        self.assertEqual(self.send("START")["state"], "RUNNING")

    def test_interpolation(self):
        self.run_shot()
        for self.now in range(100, 2001, 100):
            r = self.send("HEARTBEAT")
            if self.now == 1000:
                self.assertEqual(r["pose"], [60000,0,0])
        self.assertEqual(r["state"], "IDLE")
        self.assertEqual(r["pose"][0], 110000)

    def test_timeout(self):
        self.run_shot()
        self.now = 300
        self.assertTrue(self.send("STATUS")["warning"])
        self.now = 500
        self.assertEqual(self.send("HEARTBEAT")["fault"], "E008")
        self.assertEqual(self.send("RESET_FAULT")["state"], "LOCKED")
        self.assertEqual(self.send("START")["type"], "NACK")

    def test_estop(self):
        self.run_shot()
        self.assertEqual(self.send("ESTOP", seq=0)["state"], "ESTOPPED")
        self.assertEqual(self.send("RESET_FAULT")["type"], "NACK")
        self.c.released = True
        self.assertEqual(self.send("RESET_FAULT")["state"], "LOCKED")

    def test_limits(self):
        self.assertEqual(self.upload(891000)["error"], "E006")
        self.assertEqual(self.upload(t=100)["error"], "E007")
        self.assertIn("limits", self.send("GET_LIMITS"))

    def test_overflow(self):
        self.send("BEGIN_SHOT")
        for i in range(64):
            self.point(i)
        self.assertEqual(self.point(64)["error"], "E004")
        self.assertFalse(self.c.points)

    def test_duplicate(self):
        self.run_shot()
        self.now = 200
        self.read(self.raw)
        self.assertEqual(self.c.start, 0)
        self.assertEqual(self.send("START", seq=1)["error"], "E003")

    def test_gates(self):
        self.assertEqual(self.send("START")["type"], "NACK")
        self.upload()
        self.assertEqual(self.send("ARM")["error"], "E008")
        self.send("HEARTBEAT")
        self.c.homed = False
        self.assertEqual(self.send("ARM")["error"], "E011")
        self.c.calibrated = False
        self.assertEqual(self.send("ARM")["error"], "E010")

    def test_bad_frames(self):
        for b in (b"x"*513, self.raw[:-10]+b"*ABCDEF12\n", b"{}\n"):
            self.assertEqual(self.read(b)["error"], "E001")
        self.send("BEGIN_SHOT")
        self.assertEqual(self.send("QUEUE_POINT", jib=1)["error"], "E001")
        self.assertEqual(self.send("ENABLE_HARDWARE")["type"], "NACK")

    def test_timing(self):
        self.send("BEGIN_SHOT")
        self.point(0)
        self.assertEqual(self.point(0)["error"], "E005")
        self.assertEqual(self.send("VALIDATE")["type"], "NACK")

    def test_stop(self):
        self.run_shot()
        self.now = 200
        pos = self.send("STOP")["pose"]
        self.now = 1000
        self.assertEqual(self.send("STATUS")["pose"], pos)
        self.assertFalse(self.c.points)
