"""Reject servo test on the Raspberry Pi, the same sweep as the Arduino sketch.
180 is fully retracted and 0 is fully extended."""
from time import sleep
from gpiozero import AngularServo

SERVO_PIN = "BOARD12"   # physical pin 12 on the header (GPIO18)
RETRACTED = 180
EXTENDED = 0
STEP_DELAY = 0.03       # seconds per degree, higher is slower (30 ms like the Arduino)

# Same pulse range as the Arduino Servo library (544 to 2400 microseconds)
servo = AngularServo(SERVO_PIN, min_angle=0, max_angle=180,
                     min_pulse_width=0.000544, max_pulse_width=0.0024)

def move_to(start, end):
    step = 1 if end > start else -1
    for pos in range(start, end + step, step):
        servo.angle = pos
        sleep(STEP_DELAY)

try:
    servo.angle = RETRACTED
    sleep(1)
    while True:
        move_to(RETRACTED, EXTENDED)
        sleep(0.5)
        move_to(EXTENDED, RETRACTED)
        sleep(0.5)
except KeyboardInterrupt:
    print("Stopped")
finally:
    servo.angle = RETRACTED   # park it out of the way of the belt
    sleep(0.5)
    servo.detach()