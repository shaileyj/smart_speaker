# Smart Speaker

A full smart speaker system for controlling lights, switches, fans, the thermostat, and more in my house.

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

