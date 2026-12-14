"""Provides functions with a simple interface for requesting homeassistant. Includes basic request
of general_service that doesn't return anything (requires domain, service, and entity_id),
request for weather, and setting the thermostat."""


from homeassistant_api import Client
from datetime import datetime
from API_token import token

api_url = "http://homeassistant:8123/api"

#client = Client(api_url, token)
#with client:
#    entity_groups = client.get_entities()
#    print(entity_groups)

def general_service(domain:str, service:str, entity_id:str):
    """ Takes in domain, service, and id of specific entity, then sends a request to the
    homeassistant server to perform that service for that entity"""
    client = Client(api_url, token)
    with client:
        client.trigger_service(domain, service, entity_id=entity_id)
    return True

def get_today_weather():
    """Returns a string containing information about today's weather"""
    client = Client(api_url, token)
    with client:
        response = client.trigger_service_with_response("weather", "get_forecasts", entity_id="weather.forecast_home", type="daily")
    forecast = response[1]['weather.forecast_home']['forecast'][0]
    str_forecast = "It is " + str(forecast["condition"]) + " today, with a high of " + str(forecast["temperature"]) + " and a low of " 
    str_forecast += str(forecast["templow"]) + ". The uv index is " + str(forecast["uv_index"]) + " and the humidity is " + str(forecast["humidity"])
    str_forecast += ". The expected precipitation is " + str(forecast["precipitation"]) + " inches. The wind speed is " + str(forecast["wind_speed"])
    str_forecast += " miles per hour."
    return str_forecast

def set_thermostat_temp(temp:int, mode:str, is_downstairs:bool):
    """ This function takes in the new temperature, mode(either "heat" or "cool"), and is_downstairs (which floor to adjust).
    It sends a request to the homeassistant server to adjust the thermostat on the appropriate floor to the appropriate mode
    and temperature"""
    client = Client(api_url, token)
    with client:
        if is_downstairs:
            client.trigger_service("climate", "set_temperature", entity_id="climate.nest_thermostat",
                                   temperature=temp, hvac_mode=mode)
        else:
            client.trigger_service("climate", "set_temperature", entity_id="climate.nest_thermostat_2", temperature=temp, hvac_mode=mode)
    return True

def check_api_running():
    """ Returns true if the homeassistant api is running. """
    client = Client(api_url, token)
    with client:
        response = client.check_api_running()
    return response

def find_service_ids(domain):
    """ Returns the available services for a domain. """
    client = Client(api_url, token)
    with client:
        domain = client.get_domain(domain)
        services = domain.services
        for s in services:
            print(s)

def get_current_time():
    """ Returns the current time"""
    return datetime.now().time()

if __name__ == "__main__":
    print(check_api_running())
    print(get_today_weather())
