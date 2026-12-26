import asyncio
import sys
import os
import time
import hashlib
import hmac
import base64
import uuid
import requests
from enum import IntEnum
import kitchen
import weather

class ACMode(IntEnum):
    AUTO = 1
    COOL = 2
    DRY = 3
    FAN = 4
    HEAT = 5

class ACFanSpeed(IntEnum):
    AUTO = 1
    LOW = 2
    MEDIUM = 3
    HIGH = 4


threshold_temperature = int(os.environ["THRESHOLD_TEMPERATURE"].strip())
threshold_humidity = int(os.environ["THRESHOLD_HUMIDITY"].strip())
frost_temperature = int(os.environ["FROST_TEMPERATURE"].strip())
outside_temperature = weather.currentTemperature()

mon = getattr(sys, "monitoring", None)
apiHeader = {}
token = os.environ["SWITCHBOT_TOKEN"].strip()
secret = os.environ["SWITCHBOT_SECRET"].strip()
execute = os.environ["EXECUTE"] == 'True'
nonce = uuid.uuid4()
t = int(round(time.time() * 1000))
string_to_sign = bytes('{}{}{}'.format(token, t, nonce), 'utf-8')
secret = bytes(secret, 'utf-8')
sign = base64.b64encode(hmac.new(secret, msg=string_to_sign, digestmod=hashlib.sha256).digest())

apiHeader['Authorization']=token
apiHeader['Content-Type']='application/json'
apiHeader['charset']='utf8'
apiHeader['t']=str(t)
apiHeader['sign']=str(sign, 'utf-8')
apiHeader['nonce']=str(nonce)

devices_url = "https://api.switch-bot.com/v1.1/devices"
response = requests.get(devices_url, headers=apiHeader)
devices_data = response.json()
body = devices_data.get("body", {})

def setAC(ids, temperature, power, mode=ACMode.AUTO, fan_speed=ACFanSpeed.AUTO):
    payload = {
        "command": "setAll",
        "parameter": f"{temperature},{mode},{fan_speed},{power}",
        "commandType": "command"
    }
      
    for id in ids: 
        print(f"{id["deviceName"]}: {temperature}°C, {mode.name}, fan={fan_speed.name}, {power}")         
        if execute:
            print("Executing command...")
            res = requests.post(f"{devices_url}/{id['deviceId']}/commands", headers=apiHeader, json=payload)
            print(res.json())

if __name__ == "__main__":
    remotes = body.get("infraredRemoteList", [])
    aircons = list(filter(lambda r: "Air Conditioner" in r.get("remoteType", ""), remotes))
    devices = body.get("deviceList", [])
    hub_names = dict(map(lambda d: (d["deviceId"], d["deviceName"]), devices))
    hubs = filter(lambda d: "Hub" in d.get("deviceType", ""), devices)
    hub2ac = dict(map(
        lambda h: (
            h["deviceName"],
            list(filter(lambda r: r.get("hubDeviceId") == h["deviceId"], aircons))
        ),
        hubs
    ))

    asyncio.run(kitchen.main(threshold_temperature, threshold_humidity))

    for device in devices:
        hub_id = device["deviceId"]
        hub_name = device["deviceName"]
        ac = hub2ac[hub_name]
        print(hub_name)
        data = requests.get(f"{devices_url}/{hub_id}/status", headers=apiHeader)
        status_body = data.json().get('body', {})
        print(status_body)
        if (status_body):
            temperature = status_body.get('temperature')
            humidity = status_body.get('humidity')
            if temperature < 16:
                threshold_temperature = 16
            setAC(ac, threshold_temperature,
                "on" if humidity > threshold_humidity or temperature < frost_temperature and outside_temperature < 0
                else "off",
                ACMode.HEAT if temperature < threshold_temperature else ACMode.DRY)
        print()
