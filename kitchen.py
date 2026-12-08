from os import environ
from sharp_cocoro import Cocoro, Aircon
from sharp_cocoro.devices.aircon.aircon_properties import ValueSingle

execute = environ["EXECUTE"] == 'True'

async def getDevices(cocoro):
    await cocoro.login()
    devices = await cocoro.query_devices()
    aircons = [d for d in devices if isinstance(d, Aircon)]
    for ac in aircons:
        print(f"{ac.name} aircon found, power state: {ac.get_power_status()}")
    return aircons


async def main(threshold_temperature, threshold_humidity):
    async with Cocoro(
        environ.get("COCORO_APP_SECRET"),
        environ.get("COCORO_TERMINAL_APP_ID_KEY"),
    ) as cocoro:
        aircons = await getDevices(cocoro)
        for aircon in aircons:
            humidity = int(aircon.get_property_status('BA').valueRange['code'])
            temperature = aircon.get_room_temperature()
            is_on = aircon.get_power_status()
            print(f"{aircon.name}: Temperature is {temperature}°C, Humidity is {humidity}%, Power is {'ON' if is_on else 'OFF'}")
            if humidity > threshold_humidity:
                mode = ValueSingle.OPERATION_AUTO
                aircon.queue_operation_mode_update(mode)
                print(f"{aircon.name} to {mode.name}")
                aircon.queue_power_on()
            else:
                print("Power off " + aircon.name)
                aircon.queue_power_off()
            if execute:
                print("Executing command...")
                await cocoro.execute_queued_updates(aircon)
            print()
