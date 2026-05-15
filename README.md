# JARVIS - Advanced AI Assistant

JARVIS is a highly modular, local AI assistant inspired by Iron Man's assistant.

## Features
- **Voice Interaction:** Wake word "Jarvis", Whisper STT, and pyttsx3 TTS.
- **AI Brain:** Local LLM integration via Ollama.
- **Automation:** App control, web search, screenshots, file management.
- **Vision:** Face detection using OpenCV.
- **Memory:** SQLite-based conversation history and preferences.
- **GUI:** Futuristic dark-mode interface with system monitoring.

## Installation
1. Install [Ollama](https://ollama.ai/) and pull a model: `ollama pull llama3`.
2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. (Optional) Install `ffmpeg` for Whisper if needed.

## Usage
Run the assistant with:
```bash
python jarvis.py
```

## Structure
- `core/`: Main logic integration.
- `voice/`: STT and TTS modules.
- `ai/`: Ollama LLM integration.
- `automation/`: Desktop automation actions.
- `memory/`: SQLite database management.
- `gui/`: CustomTkinter interface.
- `vision/`: OpenCV vision features.
- `plugins/`: Extensible plugin system.
