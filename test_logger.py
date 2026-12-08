import unittest
from logger import calibrate, reading_note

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

    def test_negative_gross_mass_beyond_zero_noise_is_rejected(self):
        frame = [21.0]*768
        self.assertAlmostEqual(calibrate({"counts":500-100*1.5,"surface_c":frame},500,100)["mass_kg"],-1.5)
        with self.assertRaises(ValueError):
            calibrate({"counts":500-100*150,"surface_c":frame},500,100)   # -150 kg
    def test_restart_is_told_apart_from_repeat_and_gap(self):
        prev = ("aa", 10)
        self.assertIn("restarted", reading_note(prev, {"boot_id":"bb","seq":0}))
        self.assertIn("Repeated", reading_note(prev, {"boot_id":"aa","seq":10}))
        self.assertIn("Repeated", reading_note(prev, {"boot_id":"aa","seq":4}))
        self.assertIn("Missed 2", reading_note(prev, {"boot_id":"aa","seq":13}))
        self.assertIsNone(reading_note(prev, {"boot_id":"aa","seq":11}))
        self.assertIn("restart, a repeat", reading_note((None, 10), {"seq":3}))   # old firmware
    def test_bad_mass_limits_are_refused_at_start(self):
        import sys, types
        from unittest import mock
        import logger
        for extra in (["--max-kg","nan"], ["--max-kg","0"], ["--max-kg","inf"], ["--min-kg","5"]):
            argv = ["logger.py","PORT","out.jsonl","--zero","0","--counts-per-kg","1"]+extra
            with mock.patch.object(sys, "argv", argv), mock.patch.dict(sys.modules, {"serial": types.SimpleNamespace()}):
                with self.assertRaises(SystemExit):
                    logger.main()

if __name__ == "__main__":
    unittest.main()
