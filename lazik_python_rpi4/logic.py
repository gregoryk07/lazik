########################################
# Code made by: Grzegorz "gregoryk07" Krupa
# First made date: 04.11.2026
# Modification date: 04.11.2026
########################################
from lazik_logs import log
import psutil
import json
import time

driveMotors = None
statusled = None
servos = None

osVersion = "2.0"

def setup(ver, dMotors, sled, ser):
    global driveMotors, statusled, osVersion, servos
    driveMotors = dMotors
    statusled = sled
    osVersion = ver
    servos = ser
    print(driveMotors)
    print(statusled)
    print(servos)

def get_cpu_temperature():
    try:
        with open("/sys/class/thermal/thermal_zone0/temp", "r") as f:
            return round(float(f.read().strip()) / 1000.0, 1)
    except Exception:
        return 0.0

def handleCommand(command):
    global osVersion, driveMotors
    if isinstance(command, bytes):
        log("BYTES RECEIVED", "MAIN", "COMMAND HANDLING")
        print(command[0] )
        match command[0]:
            case 0x01: # GET DATA
                psutil.cpu_percent(interval=None)
                return json.dumps({
                    "name": "lazik prototype",
                    "version": osVersion,
                    "time": time.time(),
                    "engines": driveMotors.enginePower,
                    "steer": "unimplemented",
                    "cpu_temp": get_cpu_temperature(),
                    "cpu_load": psutil.cpu_percent(interval=None)
                })
            case 0x04: # KILL ENGINES
                try:
                    driveMotors.motor(0)
                    return json.dumps({"status": 200})
                except:
                    return json.dumps({"status": 400})
            case 0x05: # SET ENGINE
                try:
                    power = command[1] / 255
                    if command[2] == 0x01:
                        power = power * -1
                    driveMotors.motor(power)
                    return json.dumps({"status": 200})
                except:
                    return json.dumps({"status": 400})
            case 0x06: # SET STEER
                try:
                    val = command[1] / 255
                    val_s = val
                    if command[2] > 0:
                        val_s = val_s * -1
                    servos.setSteer(val_s)
                    return json.dumps({"status": 200})
                except Exception as e:
                    return json.dumps({"status": 400})
            case 0x07: # SET ARM DESIRED POSITION
                try:
                    return json.dumps({"status": "NOT IMPLEMENTED"})
                except:
                    return json.dumps({"status": 400})
    return json.dumps({"status": "UNKNOWN COMMAND"})
        