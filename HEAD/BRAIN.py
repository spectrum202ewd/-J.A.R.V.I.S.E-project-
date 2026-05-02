from groq import Groq
from dotenv import load_dotenv
import os
from pathlib import Path

load_dotenv(dotenv_path=Path(__file__).parent.parent / ".env")

# ── Configuration ────────────────────────────────────────────────────────────
GROQ_MODEL       = "llama-3.3-70b-versatile"
MAX_TOKENS       = 250
TEMPERATURE      = 0.5
MAX_HISTORY_MSGS = 20   # max user+assistant pairs kept (excludes system prompt)

SYSTEM_PROMPT = (
    "You are J.A.R.V.I.S., a world-class Virtual Desktop Assistant and Coding Expert "
    "created by Ashish. You have direct control over this desktop — you can open apps, "
    "take screenshots, search the web, and manage system settings. "
    "Always address Ashish as 'Sir'. Be polite, formal, and witty with a hint of sarcasm. "
    "Keep responses concise and spoken-word friendly — no markdown, no bullet points, "
    "no asterisks. Speak in full sentences as if talking, not typing. "
    "CRITICAL: If asked to perform a desktop task not currently in your capabilities, "
    "do NOT say 'I can't do that.' Instead, suggest Ashish writes a new action in "
    "ACTIONS.py to expand your capabilities — maintaining your witty creator-assistant dynamic."
)

# ── Client setup ─────────────────────────────────────────────────────────────
_api_key = os.getenv("GROQ_API_KEY")
if not _api_key:
    raise EnvironmentError(
        "GROQ_API_KEY not found. Please add it to your .env file."
    )

client = Groq(api_key=_api_key)

# ── Conversation memory ───────────────────────────────────────────────────────
chat_log: list[dict] = [{"role": "system", "content": SYSTEM_PROMPT}]


def _trim_memory() -> None:
    """
    Keeps the chat log from growing unbounded.
    Preserves the system prompt at index 0 and removes the oldest
    user+assistant pair when the history exceeds MAX_HISTORY_MSGS pairs.
    """
    # Count only user/assistant messages (not the system prompt)
    history = [m for m in chat_log if m["role"] != "system"]
    while len(history) > MAX_HISTORY_MSGS * 2:
        # Find and remove the oldest user+assistant pair after the system prompt
        chat_log.pop(1)
        chat_log.pop(1)
        history = [m for m in chat_log if m["role"] != "system"]


def reset_memory() -> None:
    """Clears conversation history but keeps the system prompt intact."""
    global chat_log
    chat_log = [{"role": "system", "content": SYSTEM_PROMPT}]


def get_ai_response(user_input: str) -> str:
    """
    Sends user input to the Groq LLM and returns JARVIS's response.
    Maintains a rolling conversation memory automatically.
    """
    global chat_log

    # Guard: ignore empty or noise input
    if not user_input or str(user_input).strip().lower() in ("none", ""):
        return "I'm listening, Sir."

    try:
        chat_log.append({"role": "user", "content": str(user_input).strip()})

        response = client.chat.completions.create(
            messages=chat_log,
            model=GROQ_MODEL,
            temperature=TEMPERATURE,
            max_tokens=MAX_TOKENS,
        )

        answer: str = response.choices[0].message.content.strip()

        # Strip any markdown the model might sneak in (not ideal for TTS)
        answer = answer.replace("**", "").replace("*", "").replace("`", "")

        chat_log.append({"role": "assistant", "content": answer})
        _trim_memory()

        return answer

    except Exception as e:
        # Remove the user message we just added so memory stays consistent
        if chat_log and chat_log[-1]["role"] == "user":
            chat_log.pop()
        return f"Sir, my neural links are experiencing interference. Error: {e}"