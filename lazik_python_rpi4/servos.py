from adafruit_servokit import ServoKit
from lazik_logs import log

initiated = False

kit = None

def setup():
    global kit, initiated
    kit = ServoKit(channels=16)
    kit.servo[0].set_pulse_width_range(500, 2500)
    initiated = True

def setSteer(value = 0):
    val = min(max(value, -1), 1)
    d_steer = (val + 1) * 90
    log("STEER SET TO " + str(d_steer) + "deg", "SERVO", "SET ANGLE")
    if not initiated:
        log("WARN: SERVOS NOT INITIALIZED", "SERVO", "SET ANGLE")
        
        return
    try:
        kit.servo[0].angle = d_steer
    except Exception as ex:
        log("ERROR: " + str(ex), "SERVO", "SET ANGLE")