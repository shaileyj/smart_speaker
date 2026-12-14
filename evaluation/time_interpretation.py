"""This file contains one function that finds the average time to respond of the shawnserver LLM over a list of
test case strings, runs the function on 10 examples the system may receive as inputs when the file is run
These examples account for errors in speech transcription that may occur. """

import openai
import time
import json
test_cases = ["turn on Sherry's fan", "turn off the accent lights in master bedroom", 
    "Cool to 72 degrees upstairs", "Could you make it brighter in Shawn's room?", "What is the weather forecast?",
    "Where are good places to eat in Irvine, CA?", "What devices are in Bailey's room?", "toggle the fan in shaylee's room",
    "What time is it?", "toggle the light in shawn's room"]

def time_llm(tests):
    times = []
    accurate = []
    client = openai.OpenAI(base_url="http://shawnserver:8082/v1", api_key="no-key-required")
    tools = [
    {
        "type": "function",
        "function": {
        "name": "get_weather",
        "description": "Get the current weather today",
        "parameters": {},
        }
    },
    {
        "type": "function",
        "function": {
            "name" : "general_service",
            "description" : "interacts with a fan, light, or switch in the home",
            "parameters":
            {
                "type" : "object",
                "properties": {
                    "domain": {
                        "type": "string",
                        "enum" : ["light", "fan", "switch", "climate"],
                        "description": "The type of object to interact with",
                    },
                    "service": {
                        "type" : "string",
                        "enum" : ["turn_on", "turn_off", "toggle", "switch", "climate"],
                        "description" : "The service you need the device to perform. Options are turn_on, turn_off, and toggle. The fan domain additionally supports increase_speed and decrease_speed",
                    },
                    "entity_id": {
                        "type" : "string",
                        "description" : "entity_id of a device in the home"
                    }
                },
            },
            "required": ["domain", "service", "entity_id"],
            }
        },
        {
        "type": "function",
        "function": {
            "name" : "set_thermostat_temp",
            "description" : "sets temperature and mode of a thermostat in the home",
            "parameters":
            {
                "type" : "object",
                "properties": {
                    "temp": {
                        "type": "number",
                        "description": "temperature to set",
                    },
                    "mode": {
                        "type" : "string",
                        "enum" : ["heat", "cool"],
                        "description" : "Whether the thermostat should be set to heat or cool",
                    },
                    "is_downstairs": {
                        "type" : "boolean",
                        "description" : "Whether to set the downstairs thermostat or the upstairs thermostat"
                    }
                },
            },
            "required": ["temperature", "mode", "is_downstairs"],
            }
        }
    ] #LLM can use these tools to make function calls
    llm_prompt = ""
    with open("data/llm_prompt.txt", "r") as file:
        for line in file:
            llm_prompt += line
    messages = [{"role": "developer", "content": llm_prompt}]
    

    for i in range(len(tests)):
        messages.append({"role":"user", "content": tests[i]})
        start_time = time.perf_counter()
        completion = client.chat.completions.create(
            model="local-model",
            messages=messages,
            tools = tools,
            tool_choice = "auto",
            reasoning_effort = "none"
        )
        end_time = time.perf_counter()
        times.append(end_time - start_time)
        if completion.choices[0].message.tool_calls:
            kwargs = json.loads(completion.choices[0].message.tool_calls[0].function.arguments)
            function = completion.choices[0].message.tool_calls[0].function.name
            print(kwargs, function, end=" ")
        content = completion.choices[0].message.content
        messages.append({"role":"assistant", "content": content})
        print(content)
        print(completion.choices[0].message)

    print(times)
    print("average time:", sum(times)/10)
    #print(accurate)
    #print("accuray: ", accurate.count(True)/10)

time_llm(test_cases)