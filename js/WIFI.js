class WIFI {
    static createFrame(bytes) {
        const blob = new Blob([bytes], { type : "image/jpeg" });
        const url = URL.createObjectURL(blob);
        return url;
    }
    // DRIVERS
    static LAZIK_DIRECT = null
    static STEAMDECK = null
    static deviceData = {
        LazikDirect: {
            armPosition: {
                desiredX: 0,
                desiredY: 0,
                desiredZ: 0,
                baseY: 0,
                alpha: 0,
                beta: 0,
                gamma: 0,
                arm_len1: 6,
                arm_len2: 6,
                arm_len3: 3
            }
        }
    }
    static handleData = {
        LazikDirect(bytes) {
            // console.log("HANDLE", bytes[0], bytes[1], bytes[2])
            if (bytes[0] == 0xFF && bytes[1] == 0xD8 && bytes[2] == 0xFF)
            {
                const framelink = WIFI.createFrame(bytes)
                dispatchEvent(new CustomEvent("CAMERA_FRAME_RECEIVED", {
                    detail: {
                        link: framelink
                    }
                }))
            }
        }
    }
    static Connect = {
        LazikDirect: async (addr = "192.168.255.1", port = 6767, auto = false) => {
            let dev = new WebSocket("ws://" + addr + ":" + port);
            // console.log("\"LAZIK DIRECT\" CONNECTED (WIFI)")
            console.log(dev)
            dev.binaryType = "arraybuffer"
            dev.onopen = () => {

                dispatchEvent(
                    new CustomEvent("WIFI_CONFIGURED", {
                        detail: {
                            deviceType: "LAZIK_DIRECT",
                        },
                    }
                    )
                );
            }
            dev.onerror = (e) => {
                dispatchEvent(
                    new CustomEvent("WIFI_ERROR", {
                        detail: {
                            deviceType: "LAZIK_DIRECT",
                            error: e
                        }
                    })
                )
            }
            dev.onclose = (e) => {
                dispatchEvent(
                    new CustomEvent("WIFI_DISCONNECT", {
                        detail: {
                            deviceType: "LAZIK_DIRECT"
                        }
                    })
                )
            }
            dev.onmessage = (e) => {
                dispatchEvent(new CustomEvent("WIFI_RAWDATA_INCOMING", {
                    detail:
                    {
                        deviceType: "LAZIK_DIRECT",
                        data: e
                    }
                }))
                WIFI.handleData.LazikDirect(new Uint8Array(e.data));
            }
            // VARIABLES AVAILABLE:
            // dev
            // ASSIGNMENT LOGIC HERE
            // dev.oninputreport = (e) => {
            //     const { data, reportId } = e;
            //     const receivedBytes = new Uint8Array(data.buffer, data.byteOffset, data.byteLength)
            //     // const receivedBytesHexString = receivedBytes.toHex().match(/.{1,2}/g).join(' ');

            //     // console.log(reportId, receivedBytesHexString)

            //     dispatchEvent(new CustomEvent("WIFI_RAWDATA_INCOMING", {
            //         detail:
            //         {
            //             deviceType: "LAZIK_DIRECT",
            //             reportId: reportId,
            //             bytes: receivedBytes
            //         }
            //     }))

            //     WIFI.handleData.LazikDirect(reportId, receivedBytes)
            // }

            // dev.open()
            WIFI.LAZIK_DIRECT = dev;
            // dispatchEvent(new CustomEvent("WIFI_CONFIGURED", {
            //     detail: {
            //         deviceType: "LAZIK_DIRECT",
            //     },
            // }));

        }
    }
    static async TryConnectDevices(auto = false) {
        let devs = await navigator.hid.getDevices();
        for (let i = 0; i < devs.length; i++) {
            const dev = devs[i];
            WIFI.TryConnectDevice(dev, auto)
        }
    }
    static async TryConnectDevice(addr = "192.168.255.1", port = 6767, auto = false) {
        WIFI.Connect.LazikDirect(addr, port, auto)
        // WIFI.Connect.Steamdeck(dev, auto)
    }
    static Lazik = {
        setThrottle : (val) => {
            try {
                if (WIFI.LAZIK_DIRECT.readyState == WebSocket.OPEN) {
                    WIFI.LAZIK_DIRECT.send(new Uint8Array([0x05, Math.min(100, Math.max(0, Math.abs(val))) / 100 * 255, (val >= 0 ? 0x00 : 0x01)]))
                }
                else {
                    console.warn("Device not connected.");
                }
            } catch (error) {
                console.warn("Device not connected.")
            }
        },
        killThrottle : () => {
            try {
                if (WIFI.LAZIK_DIRECT.readyState == WebSocket.OPEN) {
                    WIFI.LAZIK_DIRECT.send(new Uint8Array([0x04]))
                }
                else {
                    console.warn("Device not connected.");
                }
            } catch (error) {
                console.warn("Device not connected.")
            }
        },
        setSteer : (val) => {
            try{
                if (WIFI.LAZIK_DIRECT.readyState == WebSocket.OPEN) {
                    WIFI.LAZIK_DIRECT.send(new Uint8Array([0x06, Math.min(100, Math.max(0, Math.abs(val))) / 100 * 255, (val >= 0 ? 0x00 : 0x01)]))
                }
                else{
                    console.warn("Device not connected.")
                }
            }
            catch {
                console.warn("Device not connected.")
            }
        }
    }
}
// navigator.hid.addEventListener("connect", (e) => {
//     WIFI.TryConnectDevice(e.device, true);
// })
// navigator.hid.addEventListener("disconnect", (e) => {
//     console.log(e.device.productName + " DISCONNECTED")
// })
WIFI.TryConnectDevices(true)
