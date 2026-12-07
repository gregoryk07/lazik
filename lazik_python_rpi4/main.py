########################################
# Code made by: Grzegorz "gregoryk07" Krupa
# First made date: 04.11.2026
# Modification date: 04.11.2026
#
# Code snippets used:
# Base asyncio websocket server - https://websockets.readthedocs.io/en/stable/reference/asyncio/server.html
########################################
import asyncio
from websockets.asyncio.server import serve
from lazik_logs import log, Colors
import threading
import time
import logic
import statusLED as sLED
import motors as driveMotors
from LCD1602 import CharLCD1602
import servos as servos


connected_clients = set()

threads = []

wantsToQuit = False

t_lock = threading.Lock()

async def handler(websocket):
    try:
        log("CLIENT CONNECTED", "WEBSOCKET", "CONNECTION HANDLER")
        connected_clients.add(websocket)
        async for message in websocket:
            # await websocket.send(message)
            log("MESSAGE FROM CONNECTION: " + str(message), "WEBSOCKET", "COMMUNICATION")
            await websocket.send(logic.handleCommand(message))

    except Exception as ex:
        log("ERROR WHILE HANDLING CONNECTION", "WEBSOCKET", "CONNECTION HANDLER")
        print(ex)
        pass
    finally:
        connected_clients.discard(websocket)
        log("CLIENT DISCONNECTED", "WEBSOCKET", "CONNECTION HANDLER")

def loop():
    count = 0
    lastErrMsg = "NO ERROR"
    errCount = 0
    lastWebsocketCount = 0
    while not wantsToQuit:
        try:
            if lastWebsocketCount != len(connected_clients):
                lastWebsocketCount = len(connected_clients)
                if lastWebsocketCount >= 1:
                    sLED.rgb(0, 1, 1)
                    log("WEBSOCKET LED ON", "MAIN", "LOOP")
                else:
                    log("WEBSOCKET LED OFF", "MAIN", "LOOP")
                    sLED.rgb(0, 1, 0)
            # websocketConnectedText = "NONE"
            # if len(connected_clients) == 1:
            #     websocketConnectedText = "ONE"
            # if len(connected_clients) > 1:
            #     websocketConnectedText = "MANY"
            # print(Colors.LIGHT_BLUE + "LOOP " + str(count) + Colors.END + "\t" + Colors.RED + "Error count: " + str(errCount) + "\tLast loop error: " + lastErrMsg + Colors.END + "\t" + Colors.LIGHT_GREEN + "Connected websocket clinets: " + websocketConnectedText + Colors.END, end="\r")
            # count = count + 1
            # if count >= 10:
            #     count = 0
            time.sleep(0.1)
        except Exception as ex:
            lastErrMsg = ex
            errCount = errCount + 1
            

ip_port = 6767
ip_address = "0.0.0.0"

async def main():
    async with serve(handler, ip_address, ip_port):
        count = 0
        
        await asyncio.get_running_loop().create_future()  # run forever

lcd = None

if __name__ == "__main__":
    try:
        asciiart = [
            "--------------------------------------------------",
            " ",
            "                    LAZIK OS",
            "                      v2.0",
            " ",
            "--------------------------------------------------"
        ]
        for l in asciiart:
            print(l)
        log("START", "MAIN", "STARTUP")
        try:
            lcd = CharLCD1602()
            lcd.init_lcd()
            log("DEBUG LCD FOUND", "MAIN", "STARTUP")
            lcd.write(0, 0, "Hello")
            lcd.write(0, 1, "Debug LCD ready")
        except Exception as ex:
            print(ex)
            pass
        log("CREATED THREAD FOR LOGIC LOOP", "MAIN", "STARTUP")
        sLED.setup()
        sLED.rgb(1, 0, 0)
        log("CREATING THREAD FOR LOGIC LOOP...", "MAIN", "STARTUP")
        t_logic_loop = threading.Thread(target=loop)
        threads.append(t_logic_loop)
        t_logic_loop.start()
        log("INITIALIZED PINS FOR STATUS LED", "MAIN", "STARTUP")
        driveMotors.setup()
        log("INITIALIZED PINS FOR DRIVE ENGINES", "MAIN", "STARTUP")
        servos.setup()
        log("INITIALIZED SERVOS", "MAIN", "STARTUP")
        log("FORWARDING MODULES TO LOGIC SCRIPT...", "MAIN", "STARTUP")
        logic.setup("2.0", driveMotors, sLED, servos)
        log("MODULES FORWARDED TO LOGIC SCRIPT SUCCESSFULLY", "MAIN", "STARTUP")
        sLED.rgb(1, 0, 1)
        try:
            lcd.clear()
            lcd.write(0, 0, "Engine test")
            lcd.write(0, 1, "Forward")
        except:
            pass
        driveMotors.motor(1)
        time.sleep(1)
        try:
            lcd.clear()
            lcd.write(0, 0, "Engine test")
            lcd.write(0, 1, "Backwards")
        except:
            pass
        driveMotors.motor(-1)
        time.sleep(1)
        driveMotors.motor(0)
        log("DRIVE ENGINE TEST DONE", "MAIN", "STARTUP")
        try:
            lcd.clear()
            lcd.write(0, 0, "Steer test")
            lcd.write(0, 1, "Left")
        except:
            pass
        servos.setSteer(-1)
        time.sleep(0.5)
        try:
            lcd.clear()
            lcd.write(0, 0, "Steer test")
            lcd.write(0, 1, "Right")
        except:
            pass
        servos.setSteer(1)
        time.sleep(0.5)
        servos.setSteer(0)
        log("STEER SERVOS TEST DONE", "MAIN", "STARTUP")
        
        sLED.rgb(0, 1, 0)
        try:
            lcd.clear()
            lcd.write(0, 0, "Startup sequence")
            lcd.write(0, 1, "Done!")
        except:
            pass
        asyncio.run(main())
    except KeyboardInterrupt:
        wantsToQuit = True
        t_logic_loop.join()
    except Exception as ex:
        log("ERROR: " + str(ex), "MAIN", "STARTUP")
        print("HERE")
    finally:
        log("SHUTING DOWN...", "MAIN", "PRE QUIT")
        try:
            lcd.clear()
            lcd.init_lcd(bl=0)
        except:
            pass
