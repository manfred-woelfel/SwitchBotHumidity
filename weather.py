import requests

def currentTemperature():
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": 34.6851,
        "longitude": 135.8048,
        "current": "temperature_2m"
    }
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        temperature =  response.json()["current"]["temperature_2m"]
        print(f"Outside Temperature: {temperature}°C")
        return temperature
    except Exception as e:
        print(f"Weather API error: {e}, assuming outside temperature is 10°C")
        return 10.0