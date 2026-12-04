import datetime
import webbrowser
import random
import database
import requests
import re
from urllib.parse import quote

HEADERS = {"User-Agent": "NovaVoiceAssistant/1.0 (student learning project)"}


def matches(command, phrases):
    """True if any phrase appears in the command."""
    return any(p in command for p in phrases)


def clean_command(command):
    """Fix common mishearings so matching works."""
    fixes = {
        "add not ": "add note ",
        "ad note": "add note",
        "ad not ": "add note ",
        "read my not ": "read my notes ",
        "read my notes": "read my notes",
        "show reminder ": "show reminders ",
    }
    command = command.strip()
    for wrong, right in fixes.items():
        if command.startswith(wrong.strip()) or wrong in command:
            command = command.replace(wrong, right)
    # "read my" alone almost certainly means "read my notes"
    if command == "read my":
        command = "read my notes"
    return command


def wiki_summary(topic, sentences=2):
    """Search Wikipedia and return a short summary, or None if nothing found."""
    # Step 1: find the best matching page title
    search = requests.get(
        "https://en.wikipedia.org/w/api.php",
        params={"action": "query", "list": "search", "srsearch": topic,
                "format": "json", "srlimit": 1},
        headers=HEADERS, timeout=8,
    )
    search.raise_for_status()
    results = search.json()["query"]["search"]
    if not results:
        return None

    # Step 2: get the summary of that page
    title = results[0]["title"]
    page = requests.get(
        "https://en.wikipedia.org/api/rest_v1/page/summary/" + quote(title),
        headers=HEADERS, timeout=8,
    )
    page.raise_for_status()
    extract = page.json().get("extract", "")

    # Keep only the first few sentences so it is not too long to speak
    parts = extract.split(". ")
    return ". ".join(parts[:sentences]).strip()

JOKES = [
    "Why do programmers prefer dark mode? Because light attracts bugs.",
    "Why did the developer go broke? Because he used up all his cache.",
    "I would tell you a UDP joke, but you might not get it.",
    "There are only 10 kinds of people in the world: those who understand binary and those who don't.",
]


def handle_command(command):
    """
    Takes the user's text and returns the assistant's reply as text.
    Returns None if no built-in command matched.
    """
    command = clean_command(command)

    # ===== ADD commands first =====
    # ----- Add note -----
    if command.startswith("add note") or command.startswith("note "):
        content = command
        for prefix in ("add note", "note"):
            if content.startswith(prefix):
                content = content[len(prefix):]
                break
        content = content.strip()
        if content == "":
            return "What should I note down?"
        database.add_note(content)
        return f"Saved your note: {content}"

    # ----- Add reminder -----
    if command.startswith("add reminder") or command.startswith("remind me"):
        content = (command.replace("add reminder", "", 1)
                          .replace("remind me", "", 1).strip())
        if content == "":
            return "What should I remind you about?"
        database.add_reminder(content)
        return f"Reminder saved: {content}"

    # ===== READ / SHOW commands =====
    if matches(command, ["read my notes", "read notes", "show notes",
                         "show my notes", "my notes", "short notes"]):
        notes = database.get_notes()
        if not notes:
            return "You have no notes yet."
        return "Your latest notes are: " + ". ".join(notes)

    if "clear notes" in command or "delete notes" in command:
        database.clear_notes()
        return "All notes deleted."

    if matches(command, ["show reminders", "show reminder", "my reminders",
                         "read reminders", "list reminders", "reminders"]):
        items = database.get_reminders()
        if not items:
            return "You have no reminders."
        return "Your reminders are: " + ". ".join(items)
    if "clear reminders" in command or "delete reminders" in command:
        database.clear_reminders()
        return "All reminders deleted."

    # ----- History -----
    if "history" in command:
        items = database.get_history()
        if not items:
            return "No history yet."
        return "Your last commands were: " + ". ".join(items)

    # ----- Time -----
    if "time" in command:
        now = datetime.datetime.now().strftime("%I:%M %p")
        return f"The time is {now}"

    # ----- Date -----
    if "date" in command or "today" in command:
        today = datetime.datetime.now().strftime("%A, %d %B %Y")
        return f"Today is {today}"

    # ----- Open websites -----
    if "open youtube" in command:
        webbrowser.open("https://www.youtube.com")
        return "Opening YouTube"

    if "open google" in command:
        webbrowser.open("https://www.google.com")
        return "Opening Google"

    # ----- Wikipedia -----
    if "wikipedia" in command or "who is" in command or "what is" in command:
        topic = (command.replace("wikipedia", "")
                        .replace("search for", "")
                        .replace("search", "")
                        .replace("who is", "")
                        .replace("what is", "")
                        .strip())
        if topic == "":
            return "What should I search for?"
        try:
            summary = wiki_summary(topic)
            if not summary:
                return f"Sorry, I could not find anything about {topic}."
            return summary
        except requests.exceptions.RequestException as e:
            print("WIKIPEDIA ERROR:", e)
            return "Sorry, I could not reach Wikipedia. Check your internet."
        except Exception as e:
            print("WIKIPEDIA ERROR:", e)
            return "Sorry, I had trouble searching Wikipedia."

    # ----- Joke -----
    if "joke" in command:
        return random.choice(JOKES)

    # Nothing matched
    return None