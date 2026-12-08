"""Run the unchanged firmware/code.py (CircuitPython) and logger.py against modelled hardware.

code.py is executed with stand-ins for board, busio, digitalio, usb_cdc, adafruit_mlx90640 and
adafruit_hx711 and with a virtual clock, so its infinite loop runs until a time budget is spent.
Everything it writes to the USB data port is captured, then fed to logger.py through a stand-in for
pyserial. The camera and scale see a modelled bin (see Bin).
"""
import builtins
import io
import sys
import types
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FIRMWARE = ROOT / "firmware" / "code.py"


class Stop(Exception):
    """Raised by the virtual clock when the time budget is spent."""


class Bin:
    """What the camera and the load cell see. Override attributes to inject faults."""

    def __init__(self, seed=1, surface_c=32.0, hot_c=38.0, rim_share=0.0, ambient_c=24.0,
                 pixel_noise_c=0.25, gross_kg=8.0, zero_counts=120_000, counts_per_kg=-21_000):
        rng = np.random.default_rng(seed)
        self.rng = rng
        rows, cols = np.mgrid[0:24, 0:32]
        hot = np.exp(-(((rows - 12) / 4) ** 2 + ((cols - 18) / 5) ** 2))
        field = surface_c + (hot_c - surface_c) * hot
        rim_cols = int(round(32 * rim_share / 2))          # bin rim visible at the frame's sides
        if rim_cols:
            field[:, :rim_cols] = ambient_c
            field[:, 32 - rim_cols:] = ambient_c
        self.true_field = field
        self.pixel_noise_c = pixel_noise_c
        self.gross_kg = gross_kg
        self.zero_counts, self.counts_per_kg = zero_counts, counts_per_kg
        self.camera_fails_at = set()                       # frame numbers that raise ValueError
        self.host_connected = lambda t: True
        self.frames = 0

    def frame(self):
        self.frames += 1
        if self.frames in self.camera_fails_at:
            raise ValueError("Too many retries")
        return (self.true_field + self.rng.normal(0, self.pixel_noise_c, self.true_field.shape)).ravel()

    def counts(self):
        return int(round(self.zero_counts + self.counts_per_kg * self.gross_kg + self.rng.normal(0, 30)))


def _modules(bin_: Bin, clock, out: io.BytesIO, console: list):
    board = types.SimpleNamespace(GP4="GP4", GP5="GP5", GP6="GP6", GP7="GP7")
    busio = types.SimpleNamespace(I2C=lambda scl, sda, frequency=100000: ("i2c", scl, sda, frequency))

    class DigitalInOut:
        def __init__(self, pin):
            self.pin = pin

        def switch_to_input(self):
            pass

        def switch_to_output(self, value=False):
            pass

    digitalio = types.SimpleNamespace(DigitalInOut=DigitalInOut)

    class DataPort:
        @property
        def connected(self):
            return bin_.host_connected(clock.now)

        def write(self, data):
            out.write(data)

    usb_cdc = types.SimpleNamespace(data=DataPort(), enable=lambda **kw: None)

    class RefreshRate:
        REFRESH_0_5_HZ, REFRESH_1_HZ, REFRESH_2_HZ, REFRESH_4_HZ = 0, 1, 2, 3

    class MLX90640:
        def __init__(self, i2c):
            self.refresh_rate = RefreshRate.REFRESH_1_HZ

        def getFrame(self, frame):
            # a full frame is two subpages, so it takes two refresh periods
            clock.now += 2 / {0: 0.5, 1: 1, 2: 2, 3: 4}[self.refresh_rate]
            values = bin_.frame()
            for i, v in enumerate(values):
                frame[i] = float(v)

    mlx = types.SimpleNamespace(MLX90640=MLX90640, RefreshRate=RefreshRate)

    class HX711:
        CHAN_A_GAIN_128 = "A128"

        def __init__(self, data, clock_pin):
            pass

    class AnalogIn:
        def __init__(self, hx, channel):
            pass

        @property
        def value(self):
            clock.now += 0.1                               # one conversion at 10 samples/s
            return bin_.counts()

    hx_pkg = types.ModuleType("adafruit_hx711")
    hx_mod = types.SimpleNamespace(HX711=HX711)
    ain_mod = types.SimpleNamespace(AnalogIn=AnalogIn)
    time_mod = types.SimpleNamespace(sleep=clock.sleep, monotonic=lambda: clock.now,
                                monotonic_ns=lambda: int(clock.now * 1e9))
    return {"board": board, "busio": busio, "digitalio": digitalio, "usb_cdc": usb_cdc,
            "adafruit_mlx90640": mlx, "adafruit_hx711": hx_pkg, "adafruit_hx711.hx711": hx_mod,
            "adafruit_hx711.analog_in": ain_mod, "time": time_mod}


class Clock:
    def __init__(self, budget_s):
        self.now, self.budget = 0.0, budget_s

    def sleep(self, s):
        self.now += s
        if self.now >= self.budget:
            raise Stop


def run_firmware(bin_: Bin, seconds: float):
    """Run code.py for `seconds` of virtual time. Returns (bytes written to USB data, console lines)."""
    out, console, clock = io.BytesIO(), [], Clock(seconds)
    stubs = _modules(bin_, clock, out, console)
    real_import = builtins.__import__

    def fake_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name in stubs:
            return stubs[name]
        return real_import(name, globals, locals, fromlist, level)

    namespace = {"__name__": "__main__",
                 "__builtins__": dict(vars(builtins), __import__=fake_import,
                                      print=lambda *a, **k: console.append(" ".join(map(str, a))))}
    try:
        exec(compile(FIRMWARE.read_text(encoding="utf-8"), str(FIRMWARE), "exec"), namespace)
    except Stop:
        pass
    return out.getvalue(), console


def run_logger(stream: bytes, output: Path, zero, counts_per_kg):
    """Feed captured USB bytes to the unchanged logger.main. Returns its console lines."""
    lines = io.BytesIO(stream).readlines()
    printed = []

    class Serial:
        def __init__(self, port, timeout=None):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def readline(self):
            if not lines:
                raise KeyboardInterrupt                    # end of the recording: operator stops
            return lines.pop(0)

    sys.modules["serial"] = types.SimpleNamespace(Serial=Serial)
    sys.path.insert(0, str(ROOT))
    import logger
    argv = sys.argv
    real_print = builtins.print
    sys.argv = ["logger.py", "PORT", str(output), "--zero", str(zero), "--counts-per-kg", str(counts_per_kg)]
    builtins.print = lambda *a, **k: printed.append(" ".join(map(str, a)))
    try:
        logger.main()
    except KeyboardInterrupt:
        pass
    finally:
        sys.argv, builtins.print = argv, real_print
    return printed
