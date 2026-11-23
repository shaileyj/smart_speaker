import homeassistant_client
from word2number import w2n

# expected formats:
# [service] the [possible name] (ex: turn on the fan in Shailey's room)
#    - map the possible names to (domain, entity_id)
#    - ex. "fan in Shailey's room" and "Shailey's fan", and "Shailey's room fan" should map
#      to ("fan", "fan.shaileys_room_shaileys_ceiling_fan")
#    - I think the best way to do this might be to search for all possible domains first
#      since I only need to support 3 right now for this format (light, switch, fan)
#    - once we know the domain, there's a few possible entities that could match some
#      part of the possible name + if you enumerate enough possibilities in a dictionary
#      it will actually be pretty fast
#    - also need to account for misspellings like Sean, Shaun, shaley, Shaley, Shaylee, etc.
# What is the [period] weather forecast? (ex: What is the hourly weather forecast?)
# Set the thermostat to [heat/cool] [temperature] (ex: set the thermostat to heat 75 degrees)
lights = {}
switches = {}
fans = {"fan in shaley's room": "fan.shaileys_room_shaileys_ceiling_fan",
        "fan in shelly's room": "fan.shaileys_room_shaileys_ceiling_fan",
        "fan in shirley's room": "fan.shaileys_room_shaileys_ceiling_fan",
        "fan in shaylee's room": "fan.shaileys_room_shaileys_ceiling_fan",
        "fan in shailey's room": "fan.shaileys_room_shaileys_ceiling_fan",
        "fan in shailie's room": "fan.shaileys_room_shaileys_ceiling_fan",
        "fan in shae lee's room": "fan.shaileys_room_shaileys_ceiling_fan",
        "shailey's room fan": "fan.shaileys_room_shaileys_ceiling_fan",
        "shaley's room fan" : "fan.shaileys_room_shaileys_ceiling_fan",
        "shaylee's room fan" : "fan.shaileys_room_shaileys_ceiling_fan",
        "shelly's room fan" : "fan.shaileys_room_shaileys_ceiling_fan",
        "shirley's room fan" : "fan.shaileys_room_shaileys_ceiling_fan",
        "shailie's room fan" : "fan.shaileys_room_shaileys_ceiling_fan",
        "shae lee's room fan" : "fan.shaileys_room_shaileys_ceiling_fan"}

domains = {"light": lights, "switch": switches, "fan": fans}
services = ["turn on", "turn off", "toggle", "increase speed", "decrease speed"]
def parse_transcription(text):
    text = text.lower().strip(" .!?")
    print(text)
    mode_i = text.find("heat")
    if mode_i != -1:
        mode = "heat"
        temperature = text[mode_i+5:]
        if temperature[0].isdigit():
            i = 0
            while temperature[i].isdigit():
                i += 1
            temperature = temperature[:i]
        else:
            temperature = w2n.word_to_num(temperature)
        print(mode, temperature)
        homeassistant_client.set_thermostat_temp(temperature, mode)
        return mode, temperature

    elif text.find("cool") != -1:
        mode_i = text.find("cool")
        mode = "cool"
        temperature = text[mode_i + 5:]
        if temperature[0].isdigit():
            i = 0
            while temperature[i].isdigit():
                i += 1
            temperature = temperature[:i]
        else:
            temperature = w2n.word_to_num(temperature)
        print(mode, temperature)
        homeassistant_client.set_thermostat_temp(temperature, mode)

    elif "weather" in text:
        return homeassistant_client.get_today_weather()

    else:
        #use general service
        name_i = text.find("the") + 4
        service = text[:name_i-5]
        service = service.replace(" ", "_")
        possible_name = text[name_i:]
        print("service:", service)
        print("name:", possible_name)
        #print("!" + service + "!")
        #print("!" + possible_name + "!")

        #use stored dictionary of possibilities to map to appropriate entity_id
        actual_domain = None
        for p_domain in domains.keys():
            if p_domain in possible_name:
                if possible_name in domains[p_domain]:
                    entity_id = domains[p_domain][possible_name]
                    actual_domain = p_domain
        if not actual_domain:
            return None
        else:
            print(actual_domain, service, entity_id)
            homeassistant_client.general_service(actual_domain, service, entity_id)
            return actual_domain, service, entity_id


if __name__ == "__main__":
    text = "set temperature to heat 72 degrees Fahrenheit"
    print(parse_transcription(text))