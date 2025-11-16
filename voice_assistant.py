import speech_recognition as sr
import pyttsx3
import requests

engine = pyttsx3.init()

def speak(text):
    engine.say(text)
    engine.runAndWait()

def listen():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("🎤 Listening...")
        audio = recognizer.listen(source)
    try:
        command = recognizer.recognize_google(audio)
        print(f"🗣️ You said: {command}")
        return command
    except sr.UnknownValueError:
        speak("Sorry, I didn't catch that.")
        return ""
    except sr.RequestError:
        speak("Speech recognition service failed.")
        return ""

def parse_and_send_command(command):
    import re
    import datetime
    from dateutil.parser import parse as parse_date

    # Example command: "Add goal finish project by next Friday"
    if "add goal" in command.lower():
        try:
            parts = command.lower().split("add goal")[-1].strip()
            title_deadline = re.split(r"by|before|on", parts)
            title = title_deadline[0].strip().capitalize()
            deadline_text = title_deadline[1].strip()
            deadline = parse_date(deadline_text).date()

            data = {
                "title": title,
                "description": "Added via voice command",
                "priority": "medium",
                "tags": "voice",
                "deadline": str(deadline),
                "progress_percent": 0
            }

            # Change this to your local Django endpoint
            response = requests.post("http://127.0.0.1:8000/api/voice-add-goal/", data=data)

            if response.status_code == 201:
                speak(f"✅ Goal '{title}' added successfully.")
            else:
                speak("❌ Failed to add goal.")
        except Exception as e:
            speak("⚠️ Error processing your command.")
            print(e)

if __name__ == "__main__":
    speak("Say your goal command.")
    command = listen()
    parse_and_send_command(command)
