import asyncio
from os import environ
from sharp_cocoro import Cocoro, Aircon
from sharp_cocoro.properties import ValueSingle  

async def getDevices():
    async with Cocoro(environ.get("COCORO_APP_SECRET"), environ.get("COCORO_TERMINAL_APP_ID_KEY")) as cocoro:
        await cocoro.login()
        devices = await cocoro.query_devices()
        aircons = [d for d in devices if isinstance(d, Aircon)]
        for ac in aircons:
            print("Aircon found, power state: " + str(ac.get_power_status()))
        return aircons
    
def main(threshold_temperature, threshold_humidity): 
    for aircon in asyncio.run(getDevices()):
        #aircon.dump_all_properties()
        humidity = int(aircon.get_property_status('BA').valueRange['code'])
        temperature = aircon.get_room_temperature()
        if humidity > threshold_humidity:
            print(f"Temperature is {temperature}°C, Humidity is {humidity}%, turning on dehumidifier")
            aircon.queue_operation_mode_update(ValueSingle.OPERATION_AUTO)
            print("Powering on " + aircon.name)
            #aircon.queue_power_on()
        else:
            print("Powering off " + aircon.name)
            #aircon.queue_power_off()
        print()