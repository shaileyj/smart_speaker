""" Measures the accuracy and time of whisper speech transcription models on 10 custom
test cases of possible audio inputs this particular system may hear"""


import time
from faster_whisper import WhisperModel
from record_voice import record
from speech_recognition import transcribe_speech

# audio clips:
#0 what is the weather like?
#1 set the upstairs thermostat to heat 72 degrees
#2 set the downstairs thermostat to cool 72 degrees
#3 turn on the lights in my room
#4 turn on the fan in shailey's room
#5 turn off the light in shawn's room
#6 These are some more words for testing
#7 What time is it?
#8 Shailey's room, Shailey's room, Shailey's room
#9 Can you make it a little warmer in here?

actual_text = ["what is the weather like", "set the upstairs thermostat to heat 72 degrees", 
    "set the downstairs thermostat to cool 72 degrees", "turn on the lights in my room", "turn on the fan in shailey's room",
    "turn off the light in shawn's room", "these are some more words for testing", "What time is it",
    "shailey's room, shailey's room, shailey's room", "can you make it a little warmer in here"]

start_time = time.perf_counter()
#tiny_quant_en = WhisperModel("tiny.en", device="cpu", compute_type="int8")
#tiny_quant = WhisperModel("tiny", device="cpu", compute_type="int8")
small_quant_en = WhisperModel("small", device="cpu", compute_type="int8")
#small_quant = WhisperModel("small", device="cpu", compute_type="int8")
end_time = time.perf_counter()
print("load time:", end_time-start_time)

times = []
accuracy = []
model = small_quant_en

for i in range(10):
    filename = "test_audio/test" + str(i) + ".wav"
    start_time = time.perf_counter()
    text = transcribe_speech(filename, model)
    end_time = time.perf_counter()
    text = text.lower().strip(" .!?")
    print(text)
    times.append(end_time-start_time)
    accuracy.append(text == actual_text[i])
    print(end_time-start_time)

print(accuracy)
print(times)
print("accuracy:", accuracy.count(True)/10)
print("average time:", sum(times)/10)
    #record(filename)
    


