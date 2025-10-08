# ============================================
#  AI Voice Assistant - Edith
#  Created using: OpenAI API, SpeechRecognition, pyttsx3, Wikipedia, etc.
#  Description: A simple personal assistant that can talk, search, tell jokes,
#               fetch weather, play songs, and take notes.
# ============================================

# Import required libraries
import openai
import speech_recognition as sr
import pyttsx3
import datetime
import wikipedia
import pyjokes
import requests
import webbrowser
import os
from openai import OpenAI

# ---------- CONFIGURATION ----------

API_KEY = "Use your API Key"  # Replace with your valid OpenAI API key
ASSISTANT_NAME = "Edith"      # Name of your AI assistant

# ---------- TEXT-TO-SPEECH ENGINE SETUP ----------

engine = pyttsx3.init()  # Initialize TTS engine
engine.setProperty('rate', 180)   # Set speaking speed
engine.setProperty('volume', 1.0) # Set volume (0.0 to 1.0)
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[1].id)  # Use a female voice (voice[0] = male)

# ---------- SPEAK FUNCTION ----------
def speak(text):
    """Speaks the given text aloud and prints it to console."""
    print(f"{ASSISTANT_NAME}: {text}")
    engine.say(text)
    engine.runAndWait()

# ---------- LISTEN FUNCTION ----------
def listen():
    """Listens through the microphone and converts speech to text."""
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        r.pause_threshold = 1  # Wait a bit before assuming you're done speaking
        audio = r.listen(source)

    try:
        query = r.recognize_google(audio, language='en-in')
        print(f"You: {query}")
    except sr.UnknownValueError:
        return ""  # If speech not recognized, return empty string
    return query.lower()

# ---------- OPENAI CLIENT SETUP ----------
client = OpenAI(api_key=API_KEY)

def ask_openai(prompt):
    """Sends the user's query to OpenAI and returns a response."""
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",  # Model used
        messages=[
            {"role": "system", "content": f"You are {ASSISTANT_NAME}, a helpful AI assistant."},
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message["content"]

# ---------- NOTES SYSTEM ----------
NOTES_FILE = "notes.txt"

def take_note(note_text):
    """Appends a note to the notes.txt file."""
    with open(NOTES_FILE, "a", encoding="utf-8") as f:
        f.write(note_text + "\n")
    speak("I have noted that down.")

def read_notes():
    """Reads and speaks the notes stored in notes.txt."""
    if os.path.exists(NOTES_FILE):
        with open(NOTES_FILE, "r", encoding="utf-8") as f:
            notes = f.read().strip()
        if notes:
            speak("Here are your notes:")
            speak(notes)
        else:
            speak("Your notes are empty.")
    else:
        speak("You have no saved notes.")

# ---------- MAIN COMMAND HANDLER ----------
def handle_command(query):
    """Processes user commands and performs actions accordingly."""

    # Tells the current time
    if 'time' in query:
        time_str = datetime.datetime.now().strftime("%I:%M %p")
        speak(f"The time is {time_str}")

    # Tells today's date
    elif 'date' in query:
        date_str = datetime.datetime.now().strftime("%B %d, %Y")
        speak(f"Today's date is {date_str}")

    # Wikipedia search
    elif 'wikipedia' in query:
        speak("Searching Wikipedia...")
        topic = query.replace("wikipedia", "").strip()
        try:
            summary = wikipedia.summary(topic, sentences=2)
            speak(summary)
        except:
            speak("Sorry, I couldn't find that on Wikipedia.")

    # Play song or video on YouTube
    elif 'play' in query:
        song = query.replace("play", "").strip()
        speak(f"Playing {song} on YouTube.")
        webbrowser.open(f"https://www.youtube.com/results?search_query={song}")

    # Open websites
    elif 'open youtube' in query:
        webbrowser.open("https://youtube.com")
        speak("Opening YouTube.")

    elif 'open google' in query:
        webbrowser.open("https://google.com")
        speak("Opening Google.")

    # Tell a random joke
    elif 'joke' in query:
        speak(pyjokes.get_joke())

    # Get weather update (default city: Mumbai)
    elif 'weather' in query:
        city = "Mumbai"  # You can replace this with your own city
        api_key = "db8455232d38f6640142ad4246d6b92b"  # Replace with your OpenWeatherMap key
        url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
        res = requests.get(url).json()
        if res.get("main"):
            temp = res["main"]["temp"]
            desc = res["weather"][0]["description"]
            speak(f"The weather in {city} is {desc} with a temperature of {temp}°C.")
        else:
            speak("Sorry, I couldn't fetch the weather right now.")

    # Notes system
    elif 'take note' in query:
        speak("What should I note?")
        note_text = listen()
        if note_text:
            take_note(note_text)

    elif 'read notes' in query:
        read_notes()

    # For general questions → ask OpenAI
    else:
        ai_reply = ask_openai(query)
        speak(ai_reply)

# ---------- MAIN PROGRAM LOOP ----------
if __name__ == "__main__":
    speak(f"Hello, I am {ASSISTANT_NAME}. How can I help you today?")
    while True:
        command = listen()
        if command:
            # Exit condition
            if 'exit' in command or 'quit' in command or 'stop' in command:
                speak("Goodbye!")
                break
            # Handle the given command
            handle_command(command)
