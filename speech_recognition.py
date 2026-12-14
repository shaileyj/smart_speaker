"""Uses the faster_whisper model to perform speech transcription"""

from faster_whisper import WhisperModel


def transcribe_speech(filename, model):
    print("Beginning speech recognition...")
    #model_size = "small"

    # Run on GPU with FP16
    #model = WhisperModel(model_size, device="cuda", compute_type="float16")
    # or run on GPU with INT8
    # model = WhisperModel(model_size, device="cuda", compute_type="int8_float16")
    # or run on CPU with INT8

    segments, info = model.transcribe(filename, beam_size=5)
    print("Detected language '%s' with probability %f" % (info.language, info.language_probability))

    result = ""
    for segment in segments:
        print("[%.2fs -> %.2fs] %s" % (segment.start, segment.end, segment.text))
        result += segment.text
    return result

if __name__ == "__main__":
    model = WhisperModel("tiny.en", device = "cpu", compute_type = "int8")
    print(transcribe_speech("output.wav", model))
