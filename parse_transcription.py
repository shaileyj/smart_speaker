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
fans = {"fan in shaley's room": "fan.shaileys_room_shaileys_ceiling_fan"}
domains = {"light": lights, "switch": switches, "fan": fans}
services = ["turn on", "turn off", "toggle", "increase speed", "decrease speed"]
def parse_transcription(text):
    name_i = text.find("the") + 4
    service = text[:name_i-5]
    service = service.replace(" ", "_")
    possible_name = text[name_i:]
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
        return actual_domain, service, entity_id



text = "turn on the fan in shaley's room"
print(parse_transcription(text))