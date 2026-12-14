"""Runs the full system using the parse_transcription function that only accepts commands
in certain formats."""


import os
import sys, getopt
import signal
import time
from edge_impulse_linux.audio import AudioImpulseRunner
import homeassistant_client
from parse_transcription import parse_transcription
from record_voice import record, play_sound
from speech_recognition import transcribe_speech
from faster_whisper import WhisperModel
import pyttsx3


audio_filename = "data/speech.wav"
modelfile = "/home/smartsort/smart_speaker/data/modelfile.eim"
selected_device_id = 5
engine = pyttsx3.init()
engine.setProperty("rate", 120)
#load models beforehand?
whisper = WhisperModel("tiny", device="cpu", compute_type="int8")

def main():
    with AudioImpulseRunner(modelfile) as runner:
        try:
            model_info = runner.init()
            # model_info = runner.init(debug=True, timeout=60) # to get debug print out and set longer timeout
            labels = model_info['model_parameters']['labels']
            print('Loaded runner for "' + model_info['project']['owner'] + ' / ' + model_info['project']['name'] + '"')

            #Let the library choose an audio interface suitable for this model, or pass device ID parameter to manually select a specific audio interface
            #selected_device_id = None
            #if len(args) >= 2:
            #    selected_device_id=int(args[1])
            #    print("Device ID "+ str(selected_device_id) + " has been provided as an argument.")
            keyword_buffer = 0

            for res, audio in runner.classifier(device_id=selected_device_id):
                if keyword_buffer > 0 :
                    keyword_buffer -= 1
                else:
                    print('Result (%d ms.) ' % (res['timing']['dsp'] + res['timing']['classification']), end='')
                    for label in labels:
                        score = res['result']['classification'][label]
                        print('%s: %.2f\t' % (label, score), end='')
                    print('', flush=True)
                    if res['result']['classification']['raspberry'] > 0.9:
                        play_sound("data/ding.wav")
                        keyword_buffer = 4
                        record(audio_filename)
                        text = transcribe_speech(audio_filename, whisper)
                        try:
                            result = parse_transcription(text)
                            if result:
                                engine.say(result)
                                engine.runAndWait()
                                engine.stop()
                        except KeyError:
                            engine.say("Error parsing command")
                            engine.runAndWait()
                            engine.stop()

        finally:
            if (runner):
                runner.stop()


if __name__ == "__main__":
    main()