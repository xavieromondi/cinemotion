import unittest
from backend.trajectory import plan

class TrajectoryTests(unittest.TestCase):
    def test_endpoints(self):
        a=(0,0,0,0)
        b=(80,30,-20,40)
        p=list(plan(a,b,10))
        self.assertEqual(p[0],(0,a))
        self.assertEqual(p[-1],(10,b))
        self.assertEqual(len(p),501)
    def test_limits(self):
        with self.assertRaises(ValueError):
            list(plan((0,0,0,0),(100,0,0,0),10))
    def test_invalid_duration(self):
        with self.assertRaises(ValueError):
            list(plan((0,0,0,0),(0,0,0,0),0))
