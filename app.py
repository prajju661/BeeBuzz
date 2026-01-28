"""
BeeBUZZ Backend - Flask API Server

This module handles:
- Mood detection using TextBlob sentiment analysis
- Smart command processing (time, reminders, jokes, etc.)
- API endpoints for frontend communication
"""

from datetime import datetime, timedelta
import re
import random

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from textblob import TextBlob


# Initialize Flask application
# Configure static and template folders to serve frontend files
app = Flask(
    __name__,
    static_folder="../frontend",
    template_folder="../frontend",
)

# Enable CORS for API endpoints to allow frontend requests
CORS(
    app,
    resources={r"/api/*": {"origins": "*"}},
)


def detect_mood(text: str) -> str:
    """
    Detect user mood from text using sentiment analysis.
    
    Uses TextBlob's sentiment polarity to classify mood into three categories:
    - polarity > 0.3  -> happy
    - polarity < -0.3 -> sad
    - otherwise       -> neutral
    
    Args:
        text: User input text to analyze
        
    Returns:
        str: One of 'happy', 'sad', or 'neutral'
    """
    if not text:
        return "neutral"

    lowered = text.lower()
    blob = TextBlob(text)
    polarity = blob.sentiment.polarity

    if polarity > 0.3:
        return "happy"
    if polarity < -0.3:
        return "sad"

    # Neutral polarity but explicitly sad words
    if any(w in lowered for w in ["sad", "upset", "depressed", "unhappy"]):
        return "sad"

    return "neutral"


# Predefined jokes database (Telugu + English mix)
JOKES = [
    "Okka joke chepta: Why did the computer go to the doctor? Because it had a virus ra!",
    "Light joke: Teacher adigadu, 'Why are you late?' Student cheppadu, 'Sir, traffic lo stuck ayya... in online class!'",
    "Telugu plus English joke: I bought a new phone, but signal matram old ah. Same tower ra!",
]


def handle_smart_commands(text: str):
    """
    Process smart commands from user input using rule-based intent detection.
    
    Supports Tanglish (Telugu + English) commands:
    - Greetings: "hi", "hello", "ela unnav"
    - Time queries: "what is the time", "samayam enti"
    - Open Google: "open google"
    - Jokes: "tell me a joke", "navvadaniki"
    - Reminders: "remind me in X minutes to [message]"
    
    Args:
        text: User input text
        
    Returns:
        tuple: (command_reply, extra_payload_dict)
            - command_reply: Response text for the command (None if no match)
            - extra_payload: Dict with actions like {"open_url": "...", "reminder": {...}}
    """
    lowered = text.lower()
    extra = {}
    reply = None

    # --- Simple intent detection for Telugu + English mixed text (Tanglish) ---
    # Note: we only use basic "if ... in text" checks so it stays beginner-friendly.

    # Greeting intent: hi / hello / hey / namaste / ela unnav / how are you
    if any(
        phrase in lowered
        for phrase in [
            "hi",
            "hello",
            "hey",
            "namaste",
            "namaskaram",
            "namaskaramu",
            "hey bee",
            "hi bee",
            "bee buzz",
            "beebuzz",
            "how are you",
            "ela unnav",
            "ela unnavu",
            "ela undav",
        ]
    ):
        reply = random.choice(
            [
                "Hi ra! Nenu BeeBUZZ, ela unnav?",
                "Hello! Nenu ikkade unna, cheppu em kavali.",
                "Hey, super ga undu ra! Nenu BeeBUZZ, ready to help.",
            ]
        )
        # We return early because greeting is a complete reply.
        return reply, extra

    # Time command (support both English and Tanglish words)
    # Examples: "what is the time", "time enthi", "samayam entha"
    if (
        "time" in lowered
        or "samayam" in lowered
        or "time enthi" in lowered
        or "time enti" in lowered
        or "samayam enti" in lowered
    ):
        now_str = datetime.now().strftime("%I:%M %p")
        reply = f"Ippudu time {now_str} undi."

    # Open Google (English + simple Tanglish variations)
    # Examples: "open google", "google open chey", "google open cheppu"
    if (
        "open google" in lowered
        or "google open" in lowered
        or ("google" in lowered and "open" in lowered)
    ):
        reply = "Google open chesthuna, oka second wait chey."
        extra["open_url"] = "https://www.google.com"

    # Joke
    if "joke" in lowered or "navvadaniki" in lowered:
        reply = random.choice(JOKES)

    # Reminder: very simple pattern like
    # "remind me in 2 minutes to drink water"
    # "set a reminder in 5 minutes to call mom"
    if "remind me" in lowered or "set a reminder" in lowered:
        # Try to detect "in X minute(s)"
        m = re.search(r"in\s+(\d+)\s+minute", lowered)
        minutes = int(m.group(1)) if m else None

        # Extract message after "to" if present
        reminder_message = "Your reminder"
        m_msg = re.search(r"to\s+(.+)", text, re.IGNORECASE)
        if m_msg:
            reminder_message = m_msg.group(1).strip()

        if minutes is not None:
            remind_at = datetime.now() + timedelta(minutes=minutes)
            # Send ISO time to frontend so it can schedule a timeout
            extra["reminder"] = {
                "message": reminder_message,
                "remind_at": remind_at.isoformat(),
                "minutes_from_now": minutes,
            }
            reply = (
                f"Sare, {minutes} minutes tarvata gurtu chestanu: "
                f"{reminder_message}."
            )
        else:
            reply = (
                "Reminder kosam clear ga cheppu ra, "
                "like 'remind me in 2 minutes to drink water'."
            )

    return reply, extra


def build_mood_based_reply(user_text: str, mood: str, command_reply: str | None):
    """
    Build final assistant reply combining mood detection and command response.
    
    If a command reply exists, it's used directly. Otherwise, generates
    mood-appropriate generic responses in Telugu-English mix.
    
    Args:
        user_text: Original user input (for context)
        mood: Detected mood ('happy', 'sad', 'neutral')
        command_reply: Response from smart command handler (None if no command matched)
        
    Returns:
        str: Final assistant reply with BeeBUZZ signature
    """
    if command_reply:
        base = command_reply
    else:
        # Generic small-talk replies, based on mood
        if mood == "happy":
            base = "Baagunnav anipistundi! Enti news cheppu?"
        elif mood == "sad":
            base = (
                "Ayyoo, sad ga undav ante. Matladukundam ra, "
                "em jarigindi slow ga cheppu."
            )
        elif mood == "angry":
            base = (
                "Baaga kopam ga unnattu undi. Okka deep breath teesuko, "
                "nenu help cheyadaniki unna."
            )
        else:
            base = "Sare, cheppu ra, ela help kavali nenu?"

    # Add a small BeeBUZZ style sign-off
    tail = " — BeeBUZZ ready undi, cheppu em kavali."
    return base + tail


@app.route("/")
def index():
    """
    Serve the main frontend HTML page.
    
    Returns:
        Response: index.html file from frontend folder
    """
    return send_from_directory(app.template_folder, "index.html")


@app.route("/<path:path>")
def static_proxy(path):
    """
    Serve static frontend assets (CSS, JS, images).
    
    This route handles all non-API requests and serves files
    from the frontend directory.
    
    Args:
        path: File path relative to frontend folder
        
    Returns:
        Response: Static file content
    """
    return send_from_directory(app.static_folder, path)


@app.route("/api/process", methods=["POST"])
def process_text():
    """
    Main API endpoint for processing user text input.
    
    Processes user text through:
    1. Mood detection (sentiment analysis)
    2. Smart command handling (intent detection)
    3. Reply generation (mood-aware response)
    
    Request Body:
        {
            "text": "user input text"
        }
        
    Response:
        {
            "reply": "assistant response",
            "mood": "happy|neutral|sad",
            "extra": {
                "open_url": "...",      # Optional: URL to open
                "reminder": {...}       # Optional: Reminder metadata
            }
        }
    """
    data = request.get_json(silent=True) or {}
    user_text = data.get("text", "").strip()

    if not user_text:
        return jsonify({"error": "No text provided"}), 400

    mood = detect_mood(user_text)
    command_reply, extra = handle_smart_commands(user_text)
    reply = build_mood_based_reply(user_text, mood, command_reply)

    return jsonify(
        {
            "reply": reply,
            "mood": mood,
            "extra": extra,  # e.g. {"open_url": "...", "reminder": {...}}
        }
    )


if __name__ == "__main__":
    # Run Flask dev server
    # Access: http://127.0.0.1:5000
    app.run(debug=True)

