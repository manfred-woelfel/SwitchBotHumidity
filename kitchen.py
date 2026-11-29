from os import environ
from sharp_cocoro import Cocoro, Aircon  

async def getDevice():
    async with Cocoro(environ.get("COCORO_APP_SECRET"), environ.get("COCORO_TERMINAL_APP_ID_KEY")) as cocoro:
        await cocoro.login()
        devices = await cocoro.query_devices()
        device = devices[0]

        all_props = device.get_all_properties()
        for prop in all_props:
            print(prop)

        if isinstance(device, Aircon):
            aircon = device

            print("power state")
            print(device.get_power_status())

            #device.queue_temperature_update(23.5)
            #aircon.queue_power_on()
            #device.queue_property_status_update(aircon.get_property_status(StatusCode.OPERATION_MODE))

            print(await cocoro.execute_queued_updates(aircon))
            return device
        else:
            print("The first device is not an Aircon")
