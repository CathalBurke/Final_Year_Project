"""Smooth reject servo test using the Pi's hardware PWM on GPIO18 (physical pin 12).
Needs dtoverlay=pwm,pin=18,func=2 in /boot/firmware/config.txt.
180 is fully retracted and 0 is fully extended."""
import math
import time
from pathlib import Path

CHIP = Path("/sys/class/pwm/pwmchip0")
PWM = CHIP / "pwm0"
PERIOD_NS = 20_000_000      # 50 Hz, one pulse every 20 ms
MIN_PULSE_NS = 544_000      # 0 degrees, same as the Arduino Servo library
MAX_PULSE_NS = 2_400_000    # 180 degrees

RETRACTED = 180
EXTENDED = 0
MOVE_TIME = 2.0             # seconds for one full move, higher is slower

def write(name, value):
    (PWM / name).write_text(str(value))

def setup():
    if not PWM.exists():
        (CHIP / "export").write_text("0")
        time.sleep(0.2)     # give the system a moment to create pwm0
    write("period", PERIOD_NS)
    write("enable", 1)

def set_angle(angle):
    pulse = MIN_PULSE_NS + (MAX_PULSE_NS - MIN_PULSE_NS) * angle / 180
    write("duty_cycle", int(pulse))

def move_to(start, end):
    t0 = time.monotonic()
    while True:
        t = (time.monotonic() - t0) / MOVE_TIME
        if t >= 1:
            break
        ease = (1 - math.cos(math.pi * t)) / 2   # slow start, fast middle, slow finish
        set_angle(start + (end - start) * ease)
        time.sleep(0.01)
    set_angle(end)

setup()
try:
    set_angle(RETRACTED)
    time.sleep(1)
    while True:
        move_to(RETRACTED, EXTENDED)
        time.sleep(0.5)
        move_to(EXTENDED, RETRACTED)
        time.sleep(0.5)
except KeyboardInterrupt:
    print("Stopped")
finally:
    set_angle(RETRACTED)    # park it out of the way of the belt
    time.sleep(0.5)
    write("enable", 0)