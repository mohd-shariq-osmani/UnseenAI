import sys
import multiprocessing as mp
from PySide6.QtCore import QThread, Signal

def _audio_process_loop(queue, device_type):
    # Inject PyAudio inside the new process
    import pyaudiowpatch as pyaudio
    sys.modules['pyaudio'] = pyaudio
    import speech_recognition as sr

    r = sr.Recognizer()
    r.energy_threshold = 300 if device_type == "mic" else 50 
    r.dynamic_energy_threshold = (device_type == "mic")

    try:
        with pyaudio.PyAudio() as p:
            device_idx = None
            if device_type == "loopback":
                try:
                    wasapi_info = p.get_host_api_info_by_type(pyaudio.paWASAPI)
                    default_speakers = p.get_device_info_by_index(wasapi_info["defaultOutputDevice"])
                    
                    if not default_speakers["isLoopbackDevice"]:
                        for loopback in p.get_loopback_device_info_generator():
                            if default_speakers["name"] in loopback["name"]:
                                default_speakers = loopback
                                break
                                
                    device_idx = default_speakers["index"]
                except Exception as e:
                    pass
                    
            with sr.Microphone(device_index=device_idx) as source:
                if device_type == "mic":
                    r.adjust_for_ambient_noise(source, duration=1)
                
                while True:
                    try:
                        audio = r.listen(source, timeout=1, phrase_time_limit=15)
                        text = r.recognize_google(audio)
                        if text:
                            queue.put(("text", text, device_type))
                    except sr.WaitTimeoutError:
                        continue
                    except sr.UnknownValueError:
                        continue
                    except Exception as e:
                        pass
    except Exception as e:
        queue.put(("error", str(e), device_type))

class AudioTranscriber(QThread):
    transcription_received = Signal(str, str)
    
    def __init__(self):
        super().__init__()
        self.queue = mp.Queue()
        self.mic_process = mp.Process(target=_audio_process_loop, args=(self.queue, "mic"), daemon=True)
        self.loopback_process = mp.Process(target=_audio_process_loop, args=(self.queue, "loopback"), daemon=True)
        self.running = False

    def run(self):
        self.running = True
        self.mic_process.start()
        self.loopback_process.start()
        
        while self.running:
            if not self.queue.empty():
                msg_type, msg_val, source = self.queue.get()
                if msg_type == "text":
                    self.transcription_received.emit(msg_val, source)
                elif msg_type == "error":
                    print(f"AudioWorker Error ({source}): {msg_val}")
            self.msleep(100)

    def stop(self):
        self.running = False
        if self.mic_process.is_alive():
            self.mic_process.terminate()
        if self.loopback_process.is_alive():
            self.loopback_process.terminate()
        self.wait()
