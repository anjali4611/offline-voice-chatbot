# Offline Voice Chatbot (Alexa) - README

## Overview

This is an offline voice-enabled chatbot built using Python, Tkinter, Vosk, and pyttsx3. It allows users to interact via both text and voice input, and it stores conversation history in an SQLite database.

The chatbot responds to simple FAQs and can speak responses using TTS (Text-to-Speech).

---

## Features

* Offline text and voice chatbot.
* Voice recognition using Vosk.
* Text-to-speech responses with pyttsx3.
* Stores chat history in SQLite.
* Simple Tkinter-based GUI.

---

## Requirements

* Python 3.8+
* Libraries:

  ```bash
  pip install pyttsx3 pyaudio vosk tkinter
  ```
* Vosk model:

  * Download the small English model (vosk-model-small-en-us-0.15) from [Vosk Models](https://alphacephei.com/vosk/models).
  * Extract and place the folder in the same directory as the script.

---

## Files

* `chatbot.py`: Main Python script for the chatbot.
* `chat_history.db`: SQLite database storing user input and bot responses (created automatically).
* `vosk-model-small-en-us-0.15/`: Vosk model directory (downloaded separately).

---

## Usage

1. Run the script:

   ```bash
   python chatbot.py
   ```
2. Use the text entry box to type messages and press `Send`.
3. Press the `🎤 Voice` button to speak to the chatbot.
4. The chatbot will respond in the GUI and via TTS.

---

## FAQ Commands

| User Input        | Bot Response                           |
| ----------------- | -------------------------------------- |
| hi / hello        | Hello there! / Hi! How can I help you? |
| what is your name | I'm your offline assistant Alexa.      |
| how are you       | I'm doing great, thank you!            |
| time              | Current time                           |
| date              | Today's date                           |
| bye               | Goodbye! Have a nice day!              |

Other inputs will return: "I'm not sure I understand that."

---

## Database

* The chat history is saved in `chat_history.db`.
* Table schema:

  ```sql
  CREATE TABLE chat_history (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      timestamp TEXT,
      user_input TEXT,
      bot_response TEXT
  );
  ```

---

## Notes

* Ensure the microphone is properly configured for Vosk voice recognition.
* TTS runs in a separate thread to avoid blocking the GUI.
* The GUI theme uses a dark color scheme for better visibility.

---

## License

This project is open-source and free to use for personal and educational purposes.
