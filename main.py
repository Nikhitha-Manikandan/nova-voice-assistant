import speech_recognition as sr
import pyttsx3
import database
import time
from commands import handle_command
from llm import ask_llm

# ---------- Setup ----------
engine = pyttsx3.init()

recognizer = sr.Recognizer()
recognizer.energy_threshold = 300
recognizer.non_speaking_duration = 0.5
recognizer.pause_threshold = 0.8          # wait 0.8 sec of silence before ending
recognizer.dynamic_energy_threshold = True

# Different ways Google might hear our wake word
WAKE_WORDS = ["hey nova", "innova", "a nova", "hey nov", "nova", "hey nover", "hey novo"]
# Different ways to quit (short single words are hard to hear, so we give options)
STOP_WORDS = ["stop", "exit", "quit", "bye", "goodbye", "good bye"]
AWAKE_SECONDS = 15   # how long Nova stays awake after the wake word

def speak(text):
    """Say the text out loud and also print it."""
    print("Assistant:", text)
    engine.say(text)
    engine.runAndWait()


def listen(source):
    """Listen once and return the text in lowercase ('' if nothing understood)."""
    print("Listening...")
    try:
        audio = recognizer.listen(source, timeout=5, phrase_time_limit=7)
        text = recognizer.recognize_google(audio)
        print("You said:", text)
        return text.lower()
    except sr.WaitTimeoutError:
        print("(no speech heard)")
        return ""
    except sr.UnknownValueError:
        print("(heard something, but could not understand it)")
        return ""
    except sr.RequestError:
        speak("I cannot reach the internet right now.")
        return ""


def is_stop(command):
    """True if the user wants to quit (only for short phrases)."""
    # handles "s t o p"
    if command.replace(" ", "") in STOP_WORDS:
        return True
    words = command.split()
    return len(words) <= 3 and any(w in STOP_WORDS for w in words)


def has_wake_word(command):
    """True only for short phrases, so 'what is nova' is not a wake-up call."""
    return len(command.split()) <= 3 and any(w in command for w in WAKE_WORDS)


# ---------- Main program ----------
database.init_db()
with sr.Microphone() as source:
    print("Calibrating for background noise, stay quiet for 2 seconds...")
    recognizer.adjust_for_ambient_noise(source, duration=2)   # only ONCE

    speak("Hello Nikita! I am ready. Say hey nova to wake me up, or say bye to exit.")

    awake_until = 0   # a time in the past means "asleep"

    while True:
        command = listen(source)

        if command == "":
            continue

        if is_stop(command):
            speak("Goodbye! Have a great day.")
            break

        awake = time.time() < awake_until

        # --- Asleep: only the wake word matters ---
        if not awake:
            if has_wake_word(command):
                speak("Yes, I am listening.")
                awake_until = time.time() + AWAKE_SECONDS
            else:
                print("(asleep, ignoring)")
            continue

        # --- Awake: handle the command ---
        if has_wake_word(command):
            speak("Yes, I am listening.")
            awake_until = time.time() + AWAKE_SECONDS
            continue

        reply = handle_command(command)
        if reply is None:
            reply = ask_llm(command)
        speak(reply)
        database.log_command(command, reply)

        # Stay awake a bit longer for follow-up questions
        awake_until = time.time() + AWAKE_SECONDS