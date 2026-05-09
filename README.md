# J.A.R.V.I.S.E — Just A Rather Very Intelligent System & Engine

> A personal AI assistant built with Python. It listens, thinks, speaks, and acts — so you don't have to.

![Python](https://img.shields.io/badge/Python-3.12-blue?style=flat-square&logo=python)
![Groq](https://img.shields.io/badge/AI-Groq%20LLM-orange?style=flat-square)
![Status](https://img.shields.io/badge/Status-Active%20Development-green?style=flat-square)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey?style=flat-square&logo=windows)

---

## What is J.A.R.V.I.S.E?

J.A.R.V.I.S.E is an ongoing personal productivity assistant that you talk to — and it talks back. Built entirely in Python, it combines voice recognition, AI-powered responses, and system automation into a single always-ready assistant.

This is a personal project I'm actively building and improving. New features are added regularly.

---

## Features

| Feature | Description |
|---|---|
| 🎤 **Voice Recognition** | Listens to your voice commands in real time |
| 🔊 **Text to Speech** | Responds out loud in a natural voice |
| 🤖 **AI Brain (Groq LLM)** | Answers questions and holds conversations using Groq's fast LLM API |
| 🌐 **Web Search** | Searches the web and reads back results |
| 📧 **Email Sender** | Sends emails via voice command |
| 🖥️ **App Automation** | Opens and closes applications on your PC |
| ⏰ **Smart Greetings** | Greets you based on time of day |

---

## Project Structure

```
J.A.R.V.I.S.E/
│
├── HEAD/                  # Core modules
│   ├── main.py            # Entry point — run this to start JARVIS
│   ├── BRAIN.py           # AI logic and Groq LLM integration
│   ├── EAR.py             # Voice recognition (speech to text)
│   ├── MOUTH.py           # Text to speech output
│   ├── ACTIONS.py         # Command routing and intent handling
│   ├── EMAIL.py           # Email functionality
│   ├── Wish.py            # Greeting logic
│   └── INTERRUPT_LISTENER.py  # Handles mid-speech interruptions
│
├── Automation/            # App open/close automation
│   ├── OPEN.py
│   └── CLOSE.py
│
├── Data/                  # Training and Q&A data
│   └── Brain_Data/
│
├── Training_Model/        # Custom model training
│   └── model.py
│
├── Screenshots/           # Project screenshots
├── .env                   # API keys (not included in repo)
├── .gitignore
└── README.md
```

---

## Getting Started

### Prerequisites
- Python 3.10+
- A [Groq API key](https://console.groq.com) (free)

### Installation

```bash
# 1. Clone the repo
git clone https://github.com/spectrum202ewd/-J.A.R.V.I.S.E-project-.git
cd -J.A.R.V.I.S.E-project-

# 2. Create a virtual environment
python -m venv .venv
.venv\Scripts\activate  # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up your API key
# Create a .env file in the root folder:
# GROQ_API_KEY=your_key_here

# 5. Run JARVIS
python HEAD/main.py
```

---

## Screenshots

| JARVIS in action |
|---|
| ![Screenshot](Screenshots/JARVIS_2026-04-25_03-08-50.png) |

---

## Roadmap

- [x] Voice recognition
- [x] AI responses via Groq LLM
- [x] Text to speech
- [x] Open/close apps
- [x] Send emails
- [x] Web search
- [ ] Spotify / music control
- [ ] Weather updates
- [ ] WhatsApp messaging
- [ ] Custom wake word ("Hey JARVIS")
- [ ] GUI interface

---

## Tech Stack

- **Python 3.12**
- **Groq API** — LLM for fast AI responses
- **SpeechRecognition** — voice input
- **pyttsx3 / gTTS** — voice output
- **smtplib** — email automation
- **subprocess** — app automation

---

## Author

**Ashish Kumar** — [@spectrum202ewd](https://github.com/spectrum202ewd)

> *This project is actively being developed. Star ⭐ the repo to follow progress!**

