# BeeBUZZ - Voice Assistant

A web-based voice assistant that understands Telugu + English mixed language (Tanglish) with mood detection, smart commands, and reminder functionality.

## 🚀 Features

- **Voice Input/Output**: Uses Web Speech API for speech recognition and synthesis
- **Wake Word Detection**: Activates with "Hey BeeBUZZ" or "Hi BeeBUZZ"
- **Mood Detection**: Analyzes user sentiment using TextBlob (happy, neutral, sad)
- **Smart Commands**: 
  - Time queries ("What is the time?", "samayam enti")
  - Open Google
  - Tell jokes
  - Set reminders ("remind me in 5 minutes to drink water")
- **Tanglish Support**: Understands Telugu + English mixed language naturally

## 📁 Project Structure

```
beebuzz/
├── backend/
│   ├── app.py              # Flask backend with API endpoints
│   └── requirements.txt    # Python dependencies
├── frontend/
│   ├── index.html         # Main HTML page
│   ├── style.css          # Styling
│   └── script.js          # Frontend logic (Web Speech API, UI)
├── README.md              # This file
└── .gitignore            # Git ignore rules
```

## 🛠️ Setup & Installation

### Prerequisites
- Python 3.8+
- Modern browser with Web Speech API support (Chrome, Edge, Safari)

### Backend Setup

1. **Create virtual environment** (recommended):
```bash
cd backend
python -m venv venv
```

2. **Activate virtual environment**:
   - Windows: `venv\Scripts\activate`
   - Linux/Mac: `source venv/bin/activate`

3. **Install dependencies**:
```bash
pip install -r requirements.txt
python -m textblob.download_corpora
```

4. **Run Flask server**:
```bash
python app.py
```

The backend will run at `http://127.0.0.1:5000`

### Frontend Setup

The frontend is automatically served by Flask. Simply open your browser and navigate to:
```
http://127.0.0.1:5000
```

**Note**: Allow microphone access when prompted for voice input to work.

## 📖 Usage

1. **Wake Word**: Click the mic button and say "Hey BeeBUZZ" or "Hi BeeBUZZ"
2. **Voice Commands**: After wake word, speak your command
3. **Text Input**: Type directly in the input field and press Enter or click Send
4. **Reminders**: Say "remind me in X minutes to [message]"

### Example Commands

- "What is the time?"
- "Tell me a joke"
- "Open Google"
- "Remind me in 2 minutes to drink water"
- "Hi BeeBUZZ, ela unnav?" (Telugu greeting)

## 🏗️ Architecture

### Backend (`backend/app.py`)
- **Flask API**: Serves frontend and handles `/api/process` endpoint
- **Mood Detection**: Uses TextBlob sentiment analysis
- **Intent Detection**: Rule-based pattern matching for commands
- **CORS Enabled**: Allows frontend to call backend API

### Frontend (`frontend/`)
- **Web Speech API**: Browser-native speech recognition and synthesis
- **Wake Word Detection**: Listens for activation phrases
- **Reminder Management**: Client-side scheduling with notifications
- **Responsive UI**: Modern, clean interface

## 🔧 Technology Stack

- **Backend**: Python, Flask, TextBlob, Flask-CORS
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **APIs**: Web Speech API (SpeechRecognition + SpeechSynthesis)

## 📝 API Endpoints

### POST `/api/process`
Processes user text and returns assistant response.

**Request**:
```json
{
  "text": "What is the time?"
}
```

**Response**:
```json
{
  "reply": "Ippudu time 03:45 PM undi.",
  "mood": "neutral",
  "extra": {}
}
```

## 🎯 Future Enhancements

- Persistent reminder storage (database)
- More smart commands (weather, calendar, etc.)
- Multi-language support
- Voice command history

## 📄 License

This project is open source and available for educational purposes.

## 👤 Author

Built as a demonstration of full-stack voice assistant capabilities.
