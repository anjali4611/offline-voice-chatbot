import tkinter as tk
from tkinter import scrolledtext
import pyttsx3
import sqlite3
import threading
import queue
import time
from datetime import datetime
import pyaudio
from vosk import Model, KaldiRecognizer
import json
import os

# ---------------- Database Setup ----------------
conn = sqlite3.connect("chat_history.db", check_same_thread=False)
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS chat_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT,
    user_input TEXT,
    bot_response TEXT
)
""")
conn.commit()

def save_to_db(user_input, bot_response):
    cursor.execute(
        "INSERT INTO chat_history (timestamp, user_input, bot_response) VALUES (?, ?, ?)",
        (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), user_input, bot_response)
    )
    conn.commit()

# ---------------- TTS Setup ----------------
engine = pyttsx3.init()
engine.setProperty('rate', 150)
speech_queue = queue.Queue()

def tts_worker():
    while True:
        text = speech_queue.get()
        if text is None:
            break
        try:
            engine.say(text)
            engine.runAndWait()
        except RuntimeError:
            pass
        speech_queue.task_done()

threading.Thread(target=tts_worker, daemon=True).start()

def speak(text):
    speech_queue.put(text)

# ---------------- Knowledge Base ----------------
faq = {
    "hi": "Hello there!",
    "hello": "Hi! How can I help you?",
    "what is your name": "I'm your offline assistant Alexa.",
    "how are you": "I'm doing great, thank you!",
    "time": lambda: f"The current time is {time.strftime('%H:%M:%S')}",
    "date": lambda: f"Today's date is {datetime.now().strftime('%Y-%m-%d')}",
    "bye": "Goodbye! Have a nice day!"
}

def get_bot_response(user_input):
    user_input = user_input.lower().strip()
    for key in faq:
        if key in user_input:
            response = faq[key]
            if callable(response):
                response = response()
            return response
    return "I'm not sure I understand that."

# ---------------- Input Function ----------------
def keyboard_input():
    return entry.get()

# ---------------- Vosk Voice Recognition ----------------
MODEL_PATH = os.path.join(os.path.dirname(__file__), "vosk-model-small-en-us-0.15")
if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"Vosk model folder not found at {MODEL_PATH}")

model = Model(MODEL_PATH)
rec = KaldiRecognizer(model, 16000)
p = pyaudio.PyAudio()
stream = p.open(format=pyaudio.paInt16, channels=1, rate=16000, input=True, frames_per_buffer=4096)
stream.start_stream()

def voice_input():
    speak("Listening...")
    while True:
        data = stream.read(4096, exception_on_overflow=False)
        if rec.AcceptWaveform(data):
            result = json.loads(rec.Result())
            text = result.get("text","")
            if text:
                return text

# ---------------- GUI Handlers ----------------
def send():
    user_input = keyboard_input()
    if user_input:
        chat_log.insert(tk.END, f"You: {user_input}\n")
        response = get_bot_response(user_input)
        chat_log.insert(tk.END, f"Bot: {response}\n\n")
        save_to_db(user_input, response)
        entry.delete(0, tk.END)
        chat_log.see(tk.END)
        speak(response)

def voice_thread():
    def run():
        user_input = voice_input()
        if user_input:
            chat_log.insert(tk.END, f"You (voice): {user_input}\n")
            response = get_bot_response(user_input)
            chat_log.insert(tk.END, f"Bot: {response}\n\n")
            save_to_db(user_input, response)
            chat_log.see(tk.END)
            speak(response)
    threading.Thread(target=run).start()

# ---------------- GUI Setup ----------------
root = tk.Tk()
root.title("Offline Voice Chatbot")
root.geometry("500x600")
root.configure(bg="#1e1e2e")

chat_log = scrolledtext.ScrolledText(root, wrap=tk.WORD, font=("Arial",12),
                                     bg="#2c2c3c", fg="#f8f8f2")
chat_log.pack(padx=10,pady=10, fill=tk.BOTH, expand=True)

entry = tk.Entry(root, font=("Arial",14), bg="#44475a", fg="#f8f8f2")
entry.pack(padx=10,pady=10, fill=tk.X)

frame = tk.Frame(root,bg="#1e1e2e")
frame.pack(pady=5)

send_button = tk.Button(frame,text="Send",font=("Arial",12),
                        bg="#6272a4", fg="#ffffff", command=send)
send_button.pack(side=tk.LEFT,padx=10)

voice_button = tk.Button(frame,text="🎤 Voice",font=("Arial",12),
                         bg="#50fa7b", fg="#000000", command=voice_thread)
voice_button.pack(side=tk.LEFT,padx=10)

chat_log.insert(tk.END, "Bot: Hello! I'm your offline assistant Alexa.\n\n")
speak("Hello! I'm your offline assistant Alexa.")

root.mainloop()
