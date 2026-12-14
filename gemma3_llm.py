"""This file runs the gemma3:1M LLM assistant and attempts to make it control lights, fans, etc.
through homeassistant. However, in practice, I found that this does not work at all. You can still
talk to it with TTS as a regular LLM (It's not particularly good at that either)."""


from ollama import chat, ChatResponse
import homeassistant_client
import time
import json
import pyttsx3
from record_voice import record, play_sound
from faster_whisper import WhisperModel
from speech_recognition import transcribe_speech

def llm_assistant():
    whisper = WhisperModel("tiny.en", device="cpu", compute_type="int8") #speech transcription

    engine = pyttsx3.init() #used for TTS
    engine.setProperty("rate", 120)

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
    with open("data/gemma3_prompt.txt", "r") as file:
        for line in file:
            llm_prompt += line
    messages = [{"role": "user", "content": llm_prompt}]
    print("prompt: ")
    print(llm_prompt)

    while True:
        play_sound("data/ding.wav")
        record("data/speech.wav")
        user_prompt = transcribe_speech("data/speech.wav", whisper)
        if "quit" in user_prompt.lower():
            return
        messages.append({"role":"user", "content": user_prompt})
        
        start_time = time.perf_counter()
        response = chat(
            model = "gemma3:270m",
            messages = messages,
            #tools = tools,
            #think = True
        )
        end_time = time.perf_counter()
        answer = response.message.content.lower()
        print("response time:", end_time - start_time)
        if "quit" in answer:
            return
        messages.append({"role": "assistant", "content": response.message.content})
        print(answer)

        if answer.split()[0] == "function":
            answer = answer.split()
            function = answer[1]
            print(function)
            if function == "get_today_weather":
                weather = homeassistant_client.get_today_weather()
                messages.append({"role": "assistant", "content": weather})
                print(weather)
                engine.say(weather)
                engine.runAndWait()
                engine.stop()
                #speak weather
            elif function == "general_service":
                homeassistant_client.general_service(*answer[2:])
            elif function == "set_thermostat_temp":
                homeassistant_client.set_thermostat_temp(*answer[2:])

        else:
            print(response.message.content)
            if len(response.message.content) > 0: #sometimes it gives up and stops doing anything, prevent tts saying last thing it said
                engine.say(response.message.content)
                engine.runAndWait()
                engine.stop()
            else:
                return

if __name__ == "__main__":
    llm_assistant()