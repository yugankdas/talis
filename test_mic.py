import speech_recognition as sr
try:
    with sr.Microphone() as source:
        print("Microphone confirmed.")
except Exception as e:
    print(f"Microphone failed: {e}")
