from homeassistant_api import Client
from API_token import token

api_url = "http://homeassistant:8123/api"

#client = Client(api_url, token)
#with client:
#    entity_groups = client.get_entities()
#    print(entity_groups)

def general_service(domain, service, entity_id):
    client = Client(api_url, token)
    with client:
        client.trigger_service(domain, service, entity_id=entity_id)

def get_today_weather():
    client = Client(api_url, token)
    with client:
        response = client.trigger_service_with_response("weather", "get_forecasts", entity_id="weather.forecast_home", type="daily")
    return response[1]['weather.forecast_home']['forecast'][0]

def set_thermostat_temp(temp, mode, is_downstairs):
    client = Client(api_url, token)
    with client:
        if is_downstairs:
            client.trigger_service("climate", "set_temperature", entity_id="climate.nest_thermostat",
                                   temperature=temp, hvac_mode=mode)
        else:
            client.trigger_service("climate", "set_temperature", entity_id="climate.nest_thermostat_2", temperature=temp, hvac_mode=mode)

def check_api_running():
    client = Client(api_url, token)
    with client:
        response = client.check_api_running()
    return response

def find_service_ids(domain):
    client = Client(api_url, token)
    with client:
        domain = client.get_domain(domain)
        services = domain.services
        for s in services:
            print(s)

if __name__ == "__main__":
    general_service("fan", "turn_on", "fan.shaileys_room_shaileys_ceiling_fan")
