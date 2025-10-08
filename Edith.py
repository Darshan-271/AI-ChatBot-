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

API_KEY = "Use your API Key "  
ASSISTANT_NAME = "Edith"


engine = pyttsx3.init()
engine.setProperty('rate', 180)  
engine.setProperty('volume', 1.0)  
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[1].id)  

def speak(text):
    print(f"{ASSISTANT_NAME}: {text}")
    engine.say(text)
    engine.runAndWait()


def listen():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        r.pause_threshold = 1
        audio = r.listen(source)
    try:
        query = r.recognize_google(audio, language='en-in')
        print(f"You: {query}")
    except sr.UnknownValueError:
        return ""
    return query.lower()

client = OpenAI(api_key=API_KEY)

def ask_openai(prompt):
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": f"You are {ASSISTANT_NAME}, a helpful AI assistant."},
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message["content"]

NOTES_FILE = "notes.txt"

def take_note(note_text):
    with open(NOTES_FILE, "a", encoding="utf-8") as f:
        f.write(note_text + "\n")
    speak("I have noted that down.")

def read_notes():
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


def handle_command(query):
    if 'time' in query:
        time_str = datetime.datetime.now().strftime("%I:%M %p")
        speak(f"The time is {time_str}")

    elif 'date' in query:
        date_str = datetime.datetime.now().strftime("%B %d, %Y")
        speak(f"Today's date is {date_str}")

    elif 'wikipedia' in query:
        speak("Searching Wikipedia...")
        topic = query.replace("wikipedia", "").strip()
        try:
            summary = wikipedia.summary(topic, sentences=2)
            speak(summary)
        except:
            speak("Sorry, I couldn't find that.")

    elif 'play' in query:
        song = query.replace("play", "").strip()
        speak(f"Playing {song} on YouTube.")
        webbrowser.open(f"https://www.youtube.com/results?search_query={song}")

    elif 'open youtube' in query:
        webbrowser.open("https://youtube.com")
        speak("Opening YouTube.")

    elif 'open google' in query:
        webbrowser.open("https://google.com")
        speak("Opening Google.")

    elif 'joke' in query:
        speak(pyjokes.get_joke())

    elif 'weather' in query:
        city = "Mumbai"  
        api_key = "db8455232d38f6640142ad4246d6b92b" 
        url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
        res = requests.get(url).json()
        if res.get("main"):
            temp = res["main"]["temp"]
            desc = res["weather"][0]["description"]
            speak(f"The weather in {city} is {desc} with a temperature of {temp}°C.")
        else:
            speak("Sorry, I couldn't fetch the weather.")

    elif 'take note' in query:
        speak("What should I note?")
        note_text = listen()
        if note_text:
            take_note(note_text)

    elif 'read notes' in query:
        read_notes()
   
    else:
        ai_reply = ask_openai(query)
        speak(ai_reply)


if __name__ == "__main__":
    speak(f"Hello, I am {ASSISTANT_NAME}. How can I help you today?")
    while True:
        command = listen()
        if command:
            if 'exit' in command or 'quit' in command or 'stop' in command:
                speak("Goodbye!")
                break
            handle_command(command)

