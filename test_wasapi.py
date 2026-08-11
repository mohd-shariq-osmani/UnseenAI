import sys
import pyaudiowpatch as pyaudio
sys.modules['pyaudio'] = pyaudio

import speech_recognition as sr
import time

def test_wasapi():
    r = sr.Recognizer()
    with pyaudio.PyAudio() as p:
        wasapi_info = p.get_host_api_info_by_type(pyaudio.paWASAPI)
        default_speakers = p.get_device_info_by_index(wasapi_info["defaultOutputDevice"])
        
        if not default_speakers["isLoopbackDevice"]:
            for loopback in p.get_loopback_device_info_generator():
                if default_speakers["name"] in loopback["name"]:
                    default_speakers = loopback
                    break
        device_idx = default_speakers["index"]
        print(f"Device: {device_idx}")
        
    print("Opening mic...")
    with sr.Microphone(device_index=device_idx) as source:
        print("Adjusting noise...")
        r.adjust_for_ambient_noise(source, duration=1)
        print("Listening...")
        try:
            audio = r.listen(source, timeout=2)
            print("Got audio")
        except sr.WaitTimeoutError:
            print("Timeout")

if __name__ == "__main__":
    test_wasapi()
