# Nova: AI Voice Assistant

A Python voice assistant that listens, understands, remembers and answers,
built as a learning project.

## Features
- Wake word activation ("Hey Nova") with an awake/asleep state
- Speech-to-text and text-to-speech
- Built-in commands: time, date, jokes, open websites, Wikipedia summaries
- SQLite memory: notes, reminders and command history
- LLM fallback (Google Gemini) for questions that built-in commands cannot answer

## How it works
Microphone -> Speech-to-Text -> Command matching -> (LLM fallback) -> Text-to-Speech

## Project structure
- `main.py`: audio loop and wake-word logic
- `commands.py`: built-in command handling
- `database.py`: SQLite storage
- `llm.py`: Gemini API calls

## Setup
1. Install Python 3.10+
2. `python -m venv venv` then `venv\Scripts\activate`
3. `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and add your Gemini API key
5. `python main.py`

## Challenges I solved
- Speech recognition misheard short commands, so I added a normalisation layer
- The old Wikipedia library failed, so I called Wikipedia's REST API directly
- The LLM guessed the wrong date, so I pass today's date into the prompt

## Future improvements
- Tool calling so the LLM runs Python functions
- Tamil language support
- Simple GUI with Start/Stop buttons

Built by Nikhita Mani