import requests
import json

class OllamaClient:
    def __init__(self, model="llama3", base_url="http://localhost:11434"):
        self.model = model
        self.base_url = base_url

    def generate_response(self, prompt, context=None):
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "system": "You are JARVIS, a highly advanced, intelligent, and confident AI assistant. You are professional, helpful, and slightly futuristic. Address the user as 'Sir' or 'Ma'am'. Keep responses concise and intelligent."
        }
        if context:
            payload["context"] = context

        try:
            response = requests.post(url, json=payload)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e), "response": "I'm sorry, Sir, I'm having trouble connecting to my core brain."}

class AICore:
    def __init__(self, memory_manager):
        self.ollama = OllamaClient()
        self.memory = memory_manager
        self.context = []

    def get_response(self, user_input):
        history = self.memory.get_recent_conversations(limit=5)
        context_prompt = ""
        for role, content in history:
            context_prompt += f"{role}: {content}\n"

        full_prompt = f"{context_prompt}User: {user_input}\nJARVIS:"

        result = self.ollama.generate_response(full_prompt)

        if "error" in result:
            return result["response"]

        ai_response = result.get("response", "I am processing that, Sir.")

        self.memory.add_conversation("User", user_input)
        self.memory.add_conversation("JARVIS", ai_response)

        return ai_response
