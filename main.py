import os
import sys, getopt
import signal
import time
from edge_impulse_linux.audio import AudioImpulseRunner
import homeassistant_client
from parse_transcription import parse_transcription
from record_voice import record
from speech_recognition import transcribe_speech
from faster_whisper import WhisperModel

audio_filename = "speech.wav"
modelfile = "/home/smartsort/smart_speaker/modelfile.eim"
selected_device_id = 5

def wait_for_keyword():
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

            for res, audio in runner.classifier(device_id=selected_device_id):
                if "classification" in res["result"].keys():
                    print('Result (%d ms.) ' % (res['timing']['dsp'] + res['timing']['classification']), end='')
                    for label in labels:
                        score = res['result']['classification'][label]
                        print('%s: %.2f\t' % (label, score), end='')
                    print('', flush=True)
                    if res['result']['classification']['raspberry'] > 0.8:
                        return
                elif "freeform" in res['result'].keys():
                    print('Result (%d ms.)' % (res['timing']['dsp'] + res['timing']['classification']))
                    for i in range(0, len(res['result']['freeform'])):
                        print(f'    Freeform output {i}:', ", ".join(f"{x:.4f}" for x in res['result']['freeform'][i]))
                else:
                    print('Result (%d ms.)' % (res['timing']['dsp'] + res['timing']['classification']))
                    print(res['result'])

        finally:
            if (runner):
                runner.stop()


def main():
    #load models beforehand?
    whisper = WhisperModel("tiny", device="cpu", compute_type="int8")

    wait_for_keyword()
    record(audio_filename)
    text = transcribe_speech(audio_filename, whisper)
    args = parse_transcription(text)
    if not args:
        print('Error parsing command')

if __name__ == "__main__":
    main()