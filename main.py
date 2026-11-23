import homeassistant_client
from parse_transcription import parse_transcription
from record_voice import record
from speech_recognition import transcribe_speech
audio_filename = "speech.wav"

def main():
    record(audio_filename)
    text = transcribe_speech(audio_filename)
    args = parse_transcription(text)
    if not args:
        print('Error parsing command')

if __name__ == "__main__":
    main()