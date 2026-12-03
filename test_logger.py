import unittest
from logger import calibrate

class LoggerChecks(unittest.TestCase):
    def test_signed_calibration_preserves_raw_frame(self):
        frame = [21.0]*767+[30.0]
        record = calibrate({"counts":300, "surface_c":frame},500,-100)
        self.assertEqual(record["mass_kg"],2)
        self.assertEqual(record["peak_c"],30)
        self.assertEqual(record["surface_c"],frame)
    def test_rejects_incomplete_and_nonfinite_frames(self):
        for frame in [[20]*767,[float("nan")]*768]:
            with self.assertRaises(ValueError):
                calibrate({"surface_c":frame,"counts":0},0,1)

if __name__ == "__main__":
    unittest.main()
