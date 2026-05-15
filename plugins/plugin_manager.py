class BasePlugin:
    def __init__(self, jarvis_core):
        self.jarvis = jarvis_core

    def can_handle(self, command):
        return False

    def handle(self, command):
        return "Not implemented."

class WeatherPlugin(BasePlugin):
    def can_handle(self, command):
        return "weather" in command.lower()

    def handle(self, command):
        return "Sir, the forecast predicts optimal conditions for digital assistance."

class CalculatorPlugin(BasePlugin):
    def can_handle(self, command):
        return "calculate" in command.lower()

    def handle(self, command):
        return "I can help with calculations, Sir. Please provide the numbers."
