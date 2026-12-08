"""CircuitPython on Raspberry Pi Pico 2. Stream uncalibrated measurements."""
import json
import os
import time
import board
import busio
import digitalio
import usb_cdc
import adafruit_mlx90640
from adafruit_hx711.hx711 import HX711
from adafruit_hx711.analog_in import AnalogIn

i2c = busio.I2C(board.GP5, board.GP4, frequency=400000)
camera = adafruit_mlx90640.MLX90640(i2c)
camera.refresh_rate = adafruit_mlx90640.RefreshRate.REFRESH_2_HZ
data = digitalio.DigitalInOut(board.GP6)
data.switch_to_input()
clock = digitalio.DigitalInOut(board.GP7)
clock.switch_to_output(value=False)
scale = AnalogIn(HX711(data, clock), HX711.CHAN_A_GAIN_128)
frame = [0.0] * 768
seq = 0  # numbers each sent reading, so the logger can see gaps and restarts
boot_id = "%08x" % int.from_bytes(os.urandom(4), "big")  # new at every power-up or reset
while True:
    if usb_cdc.data.connected:
        try:
            camera.getFrame(frame)
            uptime_ms = time.monotonic_ns() // 1_000_000  # when the frame was read, device clock
            record = {"boot_id": boot_id, "seq": seq, "uptime_ms": uptime_ms, "counts": scale.value,
                      "surface_c": [round(t, 2) for t in frame]}
            usb_cdc.data.write((json.dumps(record) + "\n").encode())
            seq += 1
        except (ValueError, RuntimeError, OSError) as error:
            print("Sample skipped", error)
    time.sleep(1)
