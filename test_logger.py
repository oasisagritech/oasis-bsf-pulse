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

    def test_impossible_or_corrupt_readings_are_rejected_not_fatal(self):
        frame = [21.0]*768
        with self.assertRaises(ValueError):
            calibrate({"counts":1e308,"surface_c":frame},-1e308,1)    # overflows to inf
        with self.assertRaises(ValueError):
            calibrate({"counts":True,"surface_c":frame},0,1)
        with self.assertRaises(ValueError):
            calibrate({"counts":500+100*250,"surface_c":frame},500,100)   # 250 kg
        self.assertEqual(calibrate({"counts":500+100*250,"surface_c":frame},500,100,max_kg=300)["mass_kg"],250)
    def test_sequence_and_device_clock_are_kept(self):
        r = calibrate({"seq":7,"uptime_ms":12345,"counts":300,"surface_c":[21.0]*768},500,-100)
        self.assertEqual((r["seq"],r["uptime_ms"]),(7,12345))

if __name__ == "__main__":
    unittest.main()
