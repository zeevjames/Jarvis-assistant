import speech_recognition as sr
import pyttsx3
import webbrowser
import datetime
import os
import json
import threading
import time

# Optional AI (only if you add key)
USE_AI = False
try:
    from openai import OpenAI
    from dotenv import load_dotenv
    load_dotenv()
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    USE_AI = os.getenv("OPENAI_API_KEY") is not None
except:
    USE_AI = False


# ---------------- VOICE ENGINE ----------------
engine = pyttsx3.init()
engine.setProperty("rate", 175)

def speak(text):
    print("Jarvis:", text)
    engine.say(text)
    engine.runAndWait()


listener = sr.Recognizer()
listener.dynamic_energy_threshold = True


# ---------------- MEMORY SYSTEM ----------------
MEMORY_FILE = "jarvis_memory.json"

def load_memory():
    if not os.path.exists(MEMORY_FILE):
        return {}
    with open(MEMORY_FILE, "r") as f:
        return json.load(f)

def save_memory(mem):
    with open(MEMORY_FILE, "w") as f:
        json.dump(mem, f, indent=2)

memory = load_memory()


# ---------------- APP PATHS (EDIT THESE) ----------------
APPS = {
    "discord": r"C:\Users\%USERNAME%\AppData\Local\Discord\Update.exe --processStart Discord.exe",
    "spotify": r"C:\Users\%USERNAME%\AppData\Roaming\Spotify\Spotify.exe",
    "fortnite": r"C:\Program Files\Epic Games\Fortnite\FortniteGame\Binaries\Win64\FortniteClient-Win64-Shipping.exe"
}


def open_app(name):
    if name in APPS:
        os.system(APPS[name])
        return f"Opening {name}"
    return "I don't know that app path yet."


# ---------------- LISTEN ----------------
def listen():
    with sr.Microphone() as source:
        listener.adjust_for_ambient_noise(source, duration=0.3)
        audio = listener.listen(source)

    try:
        return listener.recognize_google(audio).lower()
    except:
        return ""


# ---------------- AI (OPTIONAL) ----------------
def ai_response(msg):
    if not USE_AI:
        return simple_brain(msg)

    try:
        res = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are Jarvis, a helpful desktop assistant."},
                {"role": "user", "content": msg}
            ]
        )
        return res.choices[0].message.content
    except:
        return simple_brain(msg)


# ---------------- BASIC BRAIN ----------------
def simple_brain(msg):
    global memory

    # TIME
    if "time" in msg:
        return datetime.datetime.now().strftime("It's %H:%M")

    # WEB
    if "youtube" in msg:
        webbrowser.open("https://youtube.com")
        return "Opening YouTube"

    if "google" in msg:
        webbrowser.open("https://google.com")
        return "Opening Google"

    # APPS
    if "open discord" in msg:
        return open_app("discord")

    if "open spotify" in msg:
        return open_app("spotify")

    if "open fortnite" in msg:
        return open_app("fortnite")

    # MEMORY WRITE
    if "remember" in msg:
        data = msg.replace("jarvis", "").replace("remember", "").strip()
        memory["note"] = data
        save_memory(memory)
        return "Got it. I’ll remember that."

    # MEMORY READ
    if "what did you remember" in msg or "recall" in msg:
        return memory.get("note", "I don't remember anything yet.")

    if "hello" in msg:
        return "Yo 😎"

    return "Not fully sure, but I heard you."


# ---------------- WAKE WORD LOOP ----------------
def jarvis_loop():
    speak("Jarvis online. Say 'Jarvis' to activate.")

    while True:
        text = listen()

        # WAKE WORD DETECTION
        if "jarvis" in text:
            speak("Yeah?")
            command = listen()

            if command == "":
                speak("Didn't catch that.")
                continue

            if "stop" in command or "shutdown" in command:
                speak("Shutting down.")
                break

            response = ai_response(command)
            speak(response)


# ---------------- ALWAYS-ON BACKGROUND MODE ----------------
def background_listener():
    while True:
        text = listen()

        # silent wake trigger
        if "jarvis" in text:
            speak("Yeah?")
            command = listen()

            if command:
                response = ai_response(command)
                speak(response)

        time.sleep(0.1)


# ---------------- START ----------------
if __name__ == "__main__":
    # Run as background assistant
    t = threading.Thread(target=background_listener)
    t.daemon = True
    t.start()

    speak("Jarvis running in background mode.")

    while True:
        time.sleep(1)
