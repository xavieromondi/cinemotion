import unittest
from simulator.studio import dispatch, shots


class StudioTest(unittest.TestCase):
    def setUp(self):
        self.config = dict(start=[10, 0, -15, 10], end=[20, 10, 0, 10],
                           duration=2, movement="flowing")
        self.addCleanup(shots.clear)

    def start(self):
        return dispatch(dict(action="start", config=self.config))

    def test_units_and_stop(self):
        r = self.start()
        self.assertEqual(r["pose"], [100000, 0, -15000])
        token = r["token"]
        self.assertEqual(dispatch(dict(action="pulse", token=token))["state"], "RUNNING")
        self.assertEqual(dispatch(dict(action="stop", token=token))["state"], "IDLE")
        self.assertNotIn(token, shots)

    def test_independent_sessions(self):
        a, b = self.start(), self.start()
        self.assertEqual(dispatch(dict(action="estop", token=a["token"]))["fault"], "E009")
        self.assertEqual(dispatch(dict(action="pulse", token=b["token"]))["state"], "RUNNING")

    def test_rejections(self):
        for update in [dict(end=[20,10,0,20]), dict(movement="random"),
                       dict(end=[90,0,0,10]), dict(end=[80,0,0,10])]:
            with self.assertRaises(ValueError):
                dispatch(dict(action="start", config=self.config | update))
        self.assertFalse(shots)
