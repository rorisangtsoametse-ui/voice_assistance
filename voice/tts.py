import pyttsx3
import threading
from utils.logger import logger

class TTSManager:
    def __init__(self):
        try:
            self.engine = pyttsx3.init()
            self._setup_voices()
        except Exception as e:
            logger.error(f"TTS Init Error: {e}")
            self.engine = None
        self.is_speaking = False
        self._stop_event = threading.Event()

    def _setup_voices(self):
        if not self.engine: return
        voices = self.engine.getProperty('voices')
        self.engine.setProperty('rate', 190)
        self.engine.setProperty('volume', 1.0)
        # Try to find a male-sounding voice for JARVIS if available
        for v in voices:
            if "David" in v.name or "Male" in v.name:
                self.engine.setProperty('voice', v.id)
                break

    def speak(self, text):
        if not self.engine:
            logger.info(f"TTS (Simulated): {text}")
            return

        self.stop() # Interrupt previous speech
        self._stop_event.clear()

        def _speak():
            self.is_speaking = True
            # Note: pyttsx3 runAndWait doesn't easily interrupt mid-sentence
            # without complex hacks, but we can stop before starting next one.
            self.engine.say(text)
            self.engine.runAndWait()
            self.is_speaking = False

        threading.Thread(target=_speak, daemon=True).start()

    def stop(self):
        if self.engine and self.is_speaking:
            try:
                self.engine.stop()
            except:
                pass
        self.is_speaking = False
        self._stop_event.set()
