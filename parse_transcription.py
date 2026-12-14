"""Manually extracts the parameters of a command from speech transcription of the user's words.
This requires commands to follow a certain format (format depends on the command). If a command
does not match any format, it simply fails, makes no requests to HomeAssistant, and returns nothing."""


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

shaileys_room = {"fan":"fan.shaileys_room_fan", "light":"light.shaileys_room_fan", "lights":"light.shaileys_room_fan"}
shawns_bedroom= {"light":"light.shawns_bedroom_main_lights", "lights":"light.shawns_bedroom_main_lights", "fan": "fan.my_room_shawns_ceiling_fan"}
master_bedroom={"light":"light.master_bedroom_main_lights", "lights": "light.master_bedroom_main_lights", "fan": "fan.master_bedroom_master_bedroom_fan",
                "accent lights": "switch.master_bedroom_accent_lights", "accent light": "switch.master_bedroom_accent_lights"}
shawns_bathroom={"exhaust": "switch.shawns_bathroom_exhaust_fan"}

locations = {"shaley's room": shaileys_room,
             "shealy's room" : shaileys_room,
             "shaly's room" : shaileys_room,
             "shelly's room": shaileys_room,
             "shirley's room": shaileys_room,
             "shaylee's room" : shaileys_room,
             "shailie's room" : shaileys_room,
             "shae lee's room" : shaileys_room,
             "shailey's room" : shaileys_room,
             "shawn's room" : shawns_bedroom,
             "shaun's room" : shawns_bedroom,
             "sean's room" : shawns_bathroom,
             "shawn's bathroom": shawns_bathroom,
             "shaun's bathroom": shawns_bathroom,
             "sean's bathroom": shawns_bathroom,
             "master bedroom" : master_bedroom,
             "my room" : shaileys_room}
services = ["turn on", "turn off", "toggle", "increase speed", "decrease speed"]
def parse_transcription(text):
    text = text.lower().strip(" .!?")
    print(text)
    mode_i = text.find("heat")
    if mode_i == -1:
        mode_i = text.find("cool")
    if mode_i != -1: #either heat or cool was found
        mode = text[mode_i:mode_i+4] # set to the value of "heat" or "cool", respectively

        if text.find("upstairs") != -1: #find which thermostat to adjust
            is_downstairs = False
        elif text.find("downstairs") != -1:
            is_downstairs = True
        else:
            return

        temperature = text[mode_i+5:]
        if temperature[0].isdigit():
            i = 0
            while temperature[i].isdigit():
                i += 1
            temperature = temperature[:i]
        else:
            temperature = w2n.word_to_num(temperature)
        print(mode, temperature, is_downstairs)
        homeassistant_client.set_thermostat_temp(temperature, mode, is_downstairs)
        return "Success" #mode, temperature, is_downstairs

    elif "weather" in text:
        return homeassistant_client.get_today_weather()

    else:
        #use general service
        name_i = text.find("the") + 4
        service = text[:name_i-5]
        service = service.replace(" ", "_")
        location_i = text.find("in") + 3
        possible_name = text[name_i:location_i-4]
        location = locations[text[location_i:]]
        entity_id = location[possible_name]
        domain = entity_id[:entity_id.find(".")]

        print("service:", service)
        print("name:", possible_name)
        #print("!" + service + "!")
        #print("!" + possible_name + "!")

        print(domain, service, entity_id)
        for s in services:
            if service in s:
                homeassistant_client.general_service(domain, s, entity_id)
                return "Success" #domain, service, entity_id

        return

if __name__ == "__main__":
    text = "toggle the accent lights in master bedroom"
    print(parse_transcription(text))