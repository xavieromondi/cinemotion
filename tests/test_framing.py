import unittest
from vision.framing import framing_error
class FramingTests(unittest.TestCase):
    def test_center(self):
        self.assertEqual(framing_error((40,40,20,20),100,100),(0,0))
    def test_right_bottom(self):
        self.assertEqual(framing_error((65,65,20,20),100,100),(0.5,0.5))
    def test_invalid(self):
        with self.assertRaises(ValueError):
            framing_error((90,90,20,20),100,100)
