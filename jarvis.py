import os
import time
import threading
import subprocess
import webbrowser
import speech_recognition as sr
import pyttsx3
import tkinter as tk
from tkinter import scrolledtext
from google import genai
from google.genai import types

# 1. API Key Setup (set GEMINI_API_KEY in environment)
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise RuntimeError("Missing GEMINI_API_KEY environment variable.")

# 2. Initialize Voice Engine
engine = pyttsx3.init()
engine.setProperty('rate', 210)  # Ubrzan govor za brži odziv

def speak(text):
    dodaj_poruku(f"JARVIS: {text}")
    # Pozivanje u zasebnoj niti spriečava zamrzavanje GUI-ja
    def run_speech():
        try:
            engine.say(text)
            engine.runAndWait()
        except Exception:
            pass
    threading.Thread(target=run_speech, daemon=True).start()

client = genai.Client(api_key=API_KEY)

# 3. Automation Tools
def otvori_aplikaciju_ili_sajt(naziv: str) -> str:
    """Open an application or website on the computer.
    Args:
        naziv: Name of the application or website (e.g., 'youtube', 'google', 'terminal', 'vscode', 'calculator').
    """
    naziv = naziv.lower()
    if "youtube" in naziv:
        webbrowser.open("https://youtube.com")
        return "Opening YouTube."
    elif "google" in naziv:
        webbrowser.open("https://google.com")
        return "Opening Google."
    elif "calculator" in naziv or "kalkulator" in naziv:
        if os.name == 'posix':
            subprocess.run(["open", "-a", "Calculator"])
        else:
            os.system("calc")
        return "Calculator is open."
    elif "terminal" in naziv:
        if os.name == 'posix':
            subprocess.run(["open", "-a", "Terminal"])
        else:
            os.system("start cmd")
        return "Terminal is open."
    elif "vscode" in naziv or "code" in naziv:
        if os.name == 'posix':
            subprocess.run(["open", "-a", "Visual Studio Code"])
        else:
            os.system("code")
        return "Visual Studio Code is open."
    else:
        webbrowser.open(f"https://www.google.com/search?q={naziv}")
        return f"Searching Google for {naziv}."

my_tools = [otvori_aplikaciju_ili_sajt]

# 4. Speech Recognition (Optimizovano za maksimalnu brzinu)
def listen():
    recognizer = sr.Recognizer()
    # Postavke za brže prepoznavanje kraja rečenice
    recognizer.pause_threshold = 0.6  # Čeka samo 0.6s tišine pre nego što pošalje snimak
    recognizer.non_speaking_duration = 0.4
    
    with sr.Microphone() as source:
        postavi_status("Listening...")
        recognizer.adjust_for_ambient_noise(source, duration=0.3)
        try:
            # Snima maksimalno 7 sekundi po komandi
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=7)
        except sr.WaitTimeoutError:
            postavi_status("Ready")
            return ""

    try:
        postavi_status("Processing...")
        text = recognizer.recognize_google(audio, language="en-US")
        dodaj_poruku(f"You: {text}")
        return text
    except sr.UnknownValueError:
        postavi_status("Ready")
        return ""
    except sr.RequestError:
        speak("Speech recognition service network issue.")
        postavi_status("Ready")
        return ""

# 5. Assistant Core Loop
is_running = False

def petlja_asistenta():
    global is_running
    config = types.GenerateContentConfig(
        system_instruction="You are JARVIS, a personal AI assistant. Be extremely concise and reply in 1 short sentence.",
        tools=my_tools,
        temperature=0.1,  # Niža temperatura za brže generisanje odgovora
    )

    MODEL_NAME = "gemini-3.8-flash"
    chat = client.chats.create(model=MODEL_NAME, config=config)

    speak("System is ready.")

    while is_running:
        user_command = listen()
        if not user_command:
            continue

        if "shut down" in user_command.lower() or "goodbye" in user_command.lower() or "exit" in user_command.lower():
            speak("Shutting down. Goodbye!")
            zaustavi_asistenta()
            break

        uspesno = False
        for pokusaj in range(2):
            try:
                response = chat.send_message(user_command)
                
                # Ako je AI pozvao alat (npr. otvaranje YouTube-a)
                if response.function_calls:
                    for call in response.function_calls:
                        if call.name == "otvori_aplikaciju_ili_sajt":
                            args = call.args
                            rezultat = otvori_aplikaciju_ili_sajt(**args)
                            speak(rezultat)
                elif response.text:
                    speak(response.text)

                uspesno = True
                break
            except Exception as e:
                if "503" in str(e) or "UNAVAILABLE" in str(e):
                    time.sleep(1)
                    continue
                else:
                    speak("An error occurred.")
                    print(f"Error: {e}")
                    break

        if not uspesno:
            speak("Server is busy, try again.")

        postavi_status("Ready")

# 6. Graphical User Interface (Tkinter GUI)
root = tk.Tk()
root.title("JARVIS AI Assistant")
root.geometry("450x550")
root.configure(bg="#1e1e2e")

# Title
label_title = tk.Label(root, text="JARVIS", font=("Helvetica", 20, "bold"), fg="#89b4fa", bg="#1e1e2e")
label_title.pack(pady=10)

# Status
label_status = tk.Label(root, text="Status: Offline", font=("Helvetica", 11), fg="#a6adc8", bg="#1e1e2e")
label_status.pack(pady=5)

# Chat Box Display
chat_box = scrolledtext.ScrolledText(root, wrap=tk.WORD, font=("Helvetica", 10), bg="#181825", fg="#cdd6f4", borderwidth=0)
chat_box.pack(padx=15, pady=10, fill=tk.BOTH, expand=True)

def dodaj_poruku(tekst):
    chat_box.configure(state='normal')
    chat_box.insert(tk.END, tekst + "\n\n")
    chat_box.configure(state='disabled')
    chat_box.yview(tk.END)

def postavi_status(tekst):
    label_status.config(text=f"Status: {tekst}")

# Control Buttons
def pokreni_nit():
    global is_running
    if not is_running:
        is_running = True
        btn_start.config(state=tk.DISABLED)
        btn_stop.config(state=tk.NORMAL)
        threading.Thread(target=petlja_asistenta, daemon=True).start()

def zaustavi_asistenta():
    global is_running
    is_running = False
    postavi_status("Offline")
    btn_start.config(state=tk.NORMAL)
    btn_stop.config(state=tk.DISABLED)

frame_buttons = tk.Frame(root, bg="#1e1e2e")
frame_buttons.pack(pady=15)

btn_start = tk.Button(frame_buttons, text="Start JARVIS", font=("Helvetica", 11, "bold"), bg="#a6e3a1", fg="#11111b", command=pokreni_nit, padx=10, pady=5)
btn_start.grid(row=0, column=0, padx=10)

btn_stop = tk.Button(frame_buttons, text="Stop", font=("Helvetica", 11, "bold"), bg="#f38ba8", fg="#11111b", command=zaustavi_asistenta, state=tk.DISABLED, padx=10, pady=5)
btn_stop.grid(row=0, column=1, padx=10)

if __name__ == "__main__":
    root.mainloop()