import speech_recognition as sr
import os
from utils.logger import logger
import whisper

class STTManager:
    def __init__(self, model_name="tiny"):
        self.recognizer = sr.Recognizer()
        self.microphone = None
        try:
            self.microphone = sr.Microphone()
        except:
            logger.error("Microphone not available.")

        # Load model once during initialization
        logger.info(f"Loading Whisper model: {model_name}")
        self.model = whisper.load_model(model_name)

    def listen(self):
        if not self.microphone: return None
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
            try:
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
                path = "temp_audio.wav"
                with open(path, "wb") as f:
                    f.write(audio.get_wav_data())
                result = self.model.transcribe(path)
                text = result.get("text", "").strip()
                os.remove(path)
                return text
            except Exception as e:
                logger.error(f"Listen error: {e}")
                return None

    def listen_for_wake_word(self, wake_word="jarvis"):
        if not self.microphone: return False
        with self.microphone as source:
            try:
                audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=2)
                path = "wake_temp.wav"
                with open(path, "wb") as f:
                    f.write(audio.get_wav_data())
                result = self.model.transcribe(path)
                text = result.get("text", "").lower()
                os.remove(path)
                return wake_word in text
            except:
                return False
