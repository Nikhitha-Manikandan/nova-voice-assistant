import os
from dotenv import load_dotenv
from google import genai
import datetime

load_dotenv()  # reads the .env file

API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY) if API_KEY else None

SYSTEM_PROMPT = (
    "You are Nova, a friendly voice assistant. Your answers are spoken aloud, "
    "so reply in one to three short sentences. No bullet points, no markdown, "
    "no emojis. If the user's words look like a speech-recognition mistake, "
    "guess the most likely meaning."
)

# Keep the last few exchanges so follow-ups like "that was funny" make sense
history = []


def ask_llm(question):
    """Send the question to Gemini and return the reply text."""
    if client is None:
        return "My AI brain is not set up. Please add your API key to the dot env file."

    history.append(f"User: {question}")
    today = datetime.datetime.now().strftime("%A, %d %B %Y")
    prompt = (SYSTEM_PROMPT
              + f"\n\nToday's date is {today}."
              + "\n\nConversation so far:\n" + "\n".join(history[-6:]) + "\nNova:")

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
        )
        answer = response.text.strip()
        history.append(f"Nova: {answer}")
        return answer
    except Exception as e:
        print("LLM ERROR:", e)
        return "Sorry, I could not reach my AI brain right now."