import threading
import time
import re
import os
from voice.stt import STTManager
from voice.tts import TTSManager
from ai.ai_engine import AICore
from memory.database import MemoryManager
from automation.actions import AutomationManager
from vision.vision_engine import VisionManager
from plugins.plugin_manager import WeatherPlugin, CalculatorPlugin
from utils.logger import logger

class JarvisCore:
    def __init__(self, gui=None):
        # Ensure directories exist
        os.makedirs("assets", exist_ok=True)
        os.makedirs("logs", exist_ok=True)

        self.gui = gui
        self.memory = MemoryManager()
        self.ai = AICore(self.memory)
        self.tts = TTSManager()
        self.automation = AutomationManager()
        self.vision = VisionManager()
        self.stt = STTManager()

        self.plugins = [
            WeatherPlugin(self),
            CalculatorPlugin(self)
        ]

        self.is_running = True
        self.is_listening = False
        self.commands = {
            r"open (.+)": self.handle_open,
            r"search for (.+)": self.handle_search,
            r"take a screenshot": lambda m: self.automation.take_screenshot(),
            r"detect faces": lambda m: f"I detect {self.vision.detect_faces()} faces, Sir.",
            r"scan qr": lambda m: self.vision.scan_qr(),
            r"read text": lambda m: self.vision.read_text(),
            r"add task (.+)": lambda m: self.memory.add_todo(m.group(1)),
            r"list tasks": lambda m: self.memory.get_todos(),
            r"remind me to (.+) in (\d+) minutes": lambda m: self.memory.add_reminder(m.group(1), m.group(2)),
            r"lock system": lambda m: self.automation.lock_pc(),
            r"spotify (play|pause|next|previous)": lambda m: self.automation.control_spotify(m.group(1)),
        }

        threading.Thread(target=self._reminder_checker, daemon=True).start()

    def _reminder_checker(self):
        while self.is_running:
            reminders = self.memory.check_reminders()
            for task in reminders:
                self.respond(f"Sir, excuse me, but you asked me to remind you to {task}.")
            time.sleep(30)

    def handle_open(self, match):
        app = match.group(1).strip()
        if "http" in app or "." in app:
            return self.automation.open_website(app)
        return self.automation.open_app(app)

    def handle_search(self, match):
        return self.automation.search_web(match.group(1).strip())

    def process_command(self, command):
        if not command: return
        logger.info(f"Processing command: {command}")

        for pattern, handler in self.commands.items():
            match = re.search(pattern, command.lower())
            if match:
                response = handler(match)
                self.respond(response)
                return

        for plugin in self.plugins:
            if plugin.can_handle(command):
                response = plugin.handle(command)
                self.respond(response)
                return

        response = self.ai.get_response(command)
        self.respond(response)

    def respond(self, text):
        if not text: return
        if self.gui:
            self.gui.append_chat("JARVIS", text)
        self.tts.speak(text)

    def start_voice_loop(self):
        if self.gui: self.gui.append_chat("System", "Authenticating...")
        while not self.vision.login_with_face():
            time.sleep(2)
        if self.gui: self.gui.append_chat("System", "Authentication successful.")
        self.respond("All systems online, Sir.")

        while self.is_running:
            if not self.is_listening:
                if self.stt.listen_for_wake_word():
                    self.is_listening = True
                    self.respond("At your service.")
            else:
                cmd = self.stt.listen()
                if cmd:
                    if "sleep" in cmd.lower():
                        self.is_listening = False
                        self.respond("Standing by.")
                    else:
                        self.process_command(cmd)
                else:
                    self.is_listening = False
            time.sleep(0.1)

    def shutdown(self):
        self.is_running = False
        self.vision.stop_camera()
        self.tts.stop()
