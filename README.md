# JARVIS — Local Voice AI Assistant

Lightweight desktop voice assistant in Python using Google Gemini tool-calling, speech recognition, text-to-speech (`pyttsx3`), and a Tkinter chat interface.

## Features
- Hands-free voice command capture with ambient noise adjustment (`SpeechRecognition`).
- Spoken responses via offline `pyttsx3` engine.
- Function-calling tools to launch local macOS/Windows apps (Terminal, VS Code, Calculator) or open websites.
- Dark-themed Tkinter GUI with live status indicator and conversation log.

## Setup
1. Install dependencies:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
2. Configure your Gemini API key (see `.env.example`):
   ```bash
   export GEMINI_API_KEY="your_key_here"
   ```
3. Run:
   ```bash
   python jarvis.py
   ```
