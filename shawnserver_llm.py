"""Runs the LLM on shawnserver using audio/TTS, provides tools for requesting homeassistant + calls
those functions when the LLM tries to call them, and runs in a loop until the user or LLM quits the session"""

import openai
import homeassistant_client
import json
import pyttsx3
from record_voice import record, play_sound
from faster_whisper import WhisperModel
from speech_recognition import transcribe_speech
import time

def llm_assistant():
    whisper = WhisperModel("tiny.en", device="cpu", compute_type="int8") #speech transcription

    engine = pyttsx3.init() #used for TTS
    engine.setProperty("rate", 120)

    client = openai.OpenAI(base_url="http://shawnserver:8082/v1", api_key="no-key-required") #used for LLM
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

    while True:
        play_sound("data/ding.wav")
        record("data/speech.wav")
        user_prompt = transcribe_speech("data/speech.wav", whisper)
        if "quit" in user_prompt.lower():
            return
        messages.append({"role":"user", "content": user_prompt})
        
        completion = client.chat.completions.create(
            model="local-model",
            messages= messages,
            tools = tools,
            tool_choice = "auto",
            reasoning_effort = "none"
        )
        if "quit" in completion.choices[0].message.content.lower():
            return
        messages.append({"role": "assistant", "content": completion.choices[0].message.content})
        print(completion)

        if completion.choices[0].message.tool_calls:
            kwargs = json.loads(completion.choices[0].message.tool_calls[0].function.arguments)
            function = completion.choices[0].message.tool_calls[0].function.name
            print(kwargs)
            print(type(kwargs))
            print(function)
            if function == "get_weather":
                weather = homeassistant_client.get_today_weather()
                messages.append({"role": "assistant", "content": weather})
                print(weather)
                engine.say(weather)
                engine.runAndWait()
                engine.stop()
                #speak weather
            elif function == "general_service":
                homeassistant_client.general_service(**kwargs)
            elif function == "set_thermostat_temp":
                homeassistant_client.set_thermostat_temp(**kwargs)

        else:
            print(completion.choices[0].message.content)
            if len(completion.choices[0].message.content) > 0: #sometimes it gives up and stops doing anything, tts says last thing it said
                engine.say(completion.choices[0].message.content)
                engine.runAndWait()
                engine.stop()

def time_llm(messages, expected):
    times = []
    accurate = []
    client = openai.OpenAI(base_url="http://shawnserver:8082/v1", api_key="no-key-required")
    for i in len(messages):
        start_time = time.perf_counter()
        completion = client.chat.completions.create(
            model="local-model",
            messages= messages,
            tools = tools,
            tool_choice = "auto",
            reasoning_effort = "none"
        )
        end_time = time.perf_counter()
        times.append(end_time - start_time)
        kwargs = json.loads(completion.choices[0].message.tool_calls[0].function.arguments)
        function = completion.choices[0].message.tool_calls[0].function.name
        accurate.append(expected[i][0] == function and expected[i][1] == kwargs)

    print(times)
    print("average time:", sum(times)/10)
    print(accurate)
    print("accuray: ", accurate.count(True)/10)



if __name__ == "__main__":
    llm_assistant()