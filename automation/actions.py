import os
import subprocess
import webbrowser
import pyautogui
import psutil
import platform
import datetime
import shlex
from utils.logger import logger

class AutomationManager:
    def __init__(self):
        self.os_type = platform.system()
        self.apps = {
            "vscode": "code",
            "notepad": "notepad.exe",
            "calculator": "calc.exe",
            "blender": "blender",
            "browser": "chrome"
        }

    def open_app(self, app_name):
        logger.info(f"Attempting to open: {app_name}")
        cmd = self.apps.get(app_name.lower(), app_name)

        # Security: Avoid shell=True with arbitrary input
        try:
            if self.os_type == "Windows":
                # Use start command safely
                subprocess.Popen(["cmd", "/c", "start", "", cmd])
            else:
                subprocess.Popen([cmd])
            return f"Opening {app_name}, Sir."
        except Exception as e:
            logger.error(f"Failed to open {app_name}: {e}")
            return f"I couldn't open {app_name}, Sir."

    def search_web(self, query):
        # webbrowser.open is generally safe as it handles the URL
        url = f"https://www.google.com/search?q={query}"
        webbrowser.open(url)
        return f"Searching for {query} on the web."

    def open_website(self, url):
        if not url.startswith("http"):
            url = "https://" + url
        webbrowser.open(url)
        return f"Opening {url}."

    def take_screenshot(self, name=None):
        if not name:
            name = f"screenshot_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        path = os.path.join("assets", name)
        try:
            pyautogui.screenshot(path)
            return f"Screenshot saved as {name} in assets, Sir."
        except Exception as e:
            logger.error(f"Screenshot failed: {e}")
            return "I failed to take a screenshot, Sir."

    def control_spotify(self, action):
        if action == "play" or action == "pause":
            pyautogui.press('playpause')
        elif action == "next":
            pyautogui.press('nexttrack')
        elif action == "previous":
            pyautogui.press('prevtrack')
        return f"Spotify {action} command sent, Sir."

    def lock_pc(self):
        if self.os_type == "Windows":
            os.system("rundll32.exe user32.dll,LockWorkStation")
            return "Locking system, Sir."
        return "Locking not supported on this platform, Sir."
