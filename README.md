# Smart Speaker

A full smart speaker system for controlling lights, switches, fans, the thermostat, and more in my house. I ran it on my Raspberry Pi 4 with a USB speaker and USB microphone, but the code can easily be compiled for any system.

# File Structure
- data
   - ding.wav (plays when speaker starts recording audio input from user)
   - gemma3_prompt.txt (prompt for an LLM that doesn't support tools)
   - llm_prompt.txt (prompt for an LLM that supports tools)
   - modelfile.eim (model weights of keyword spotting model that predicts if a user has said "raspberry")
- evaluation
  - measure_whisper.py (times the execution of different variants of faster-whisper (https://github.com/SYSTRAN/faster-whisper))
  - time_interpretation.py (times the response time of an LLM)
- test_audio (10 audio samples used for evaluation)
- homeassistant_client.py (provides functions for general service (turn on/off a light, fan, or switch), weather forecast, and adjusting thermostat
- speech_recognition.py (provides a function that uses faster-whisper to perform speech transcription)
- record_voice.py (provides functions for recording and playing audio, utilizing the PyAudio library)
- gemma3_llm.py (runs a small local LLM to interpret commands and make HomeAssistant requests or respond)
- shawnserver_llm.py (requests an external LLM to interpret commands and make HomeAssistant requests or respond)
- parse_transcription.py (attempts to parse commands according to a format and make HomeAssistant requests)
- llm_main.py (runs wake word detection and once activated, runs the LLM implementation of interpreting commands in gemma3_llm.py or shawnserver_llm.py)
- strict_commands_main.py (runs wake word detection, uses parse_transcription for one command when activated)

# Analysis
Small local LLMs such as Gemma3:1B don't function well in practice for this system in addition to taking a long time to complete inference. On one occasion, it took 40 seconds to respond to a command and chose the wrong output. Using a strict set of commands performs better for both time and accuracy, but this also depends on the accuracy of the speech transcription. An incorrect transcription is likely to result in a failure to parse, and the user will need to repeat their command until it is correctly transcribed. There is a tradeoff between the complexity of the speech transcription model and the way interpretation of commands is done, as a smarter kind of interpretation (e.g. A larger LLM) will be able to sense that mistakes occurred in transcription and be able to fix them, while a better speech transcription model could potentially make fewer mistakes in the first place. The final setup in llm_main utilizes the fastest, smallest available speech transcription model (tiny.en faster-whisper with int8 quantization) and requests an external LLM (Qwen 3.8 27B Q8_0 Swift running on a machine on the same local network) in order to maximize both time and accuracy of responses. The keyword spotting model could be a bit more accurate, but setting the threshold of predicted probability of "raspberry" very high does a good job of filtering out false positives. The full time to receive a response varies. On average, recording audio takes 5 seconds, speech transcription takes 2.84 seconds, and an LLM response takes 1.5 seconds, but there is some additional overhead from other components when running the full program.
