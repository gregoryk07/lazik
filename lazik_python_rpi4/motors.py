########################################
# Code made by: Grzegorz "gregoryk07" Krupa
# First made date: 04.11.2026
# Modification date: 04.11.2026
#
# Code snippets used:
# Base script for L293D controls for RPI4B kit - www.freenove.com
########################################
from gpiozero import DigitalOutputDevice,PWMOutputDevice
import time
from lazik_logs import log

motoRPin1 = None
motoRPin2 = None
enablePin = None

enginePower = 0

#L293D pins
def setup():
    global motoRPin1, motoRPin2, enablePin
    motoRPin1 = DigitalOutputDevice(27)
    motoRPin2 = DigitalOutputDevice(17)
    enablePin = PWMOutputDevice(22,frequency=1000)


def mapNUM(value,fromLow,fromHigh,toLow,toHigh):
    return (toHigh-toLow)*(value-fromLow) / (fromHigh-fromLow) + toLow

def motor(speed):
    value = speed * 128
    if (value > 0):  # make motor turn forward
        motoRPin1.on()        # motoRPin1 output HIHG level
        motoRPin2.off()       # motoRPin2 output LOW level
        # print ('Turn Forward...')
    elif (value < 0): # make motor turn backward
        motoRPin1.off() 
        motoRPin2.on()
        # print ('Turn Backward...')
    else :
        motoRPin1.off()
        motoRPin2.off()
        # print ('Motor Stop...')
    b=mapNUM(abs(value),0,128,0,100)
    enginePower = b / 100.0
    if value < 0:
        enginePower *= -1
    log("ENGINE POWER SET TO " + str(enginePower), "MAIN", "DRIVE MOTORS")
    enablePin.value = b / 100.0     # set dc value as the duty cycle
    # print ('The PWM duty cycle is %d%%\n'%(abs(value)*100/127))   # print PMW duty cycle.

def destroy():
    motoRPin1.close()          
    motoRPin2.close()        
    enablePin.close()
