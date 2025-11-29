# 🎙️ Cooper Technology Voice Agent

A real-time AI-powered voice assistant built with LiveKit, OpenAI, and FastAPI. This application provides an interactive voice interface for customer service, allowing users to speak naturally and receive instant AI-generated responses.

## ✨ Features

- **Real-time Voice Interaction**: Speak naturally and get instant AI responses
- **Low Latency**: Optimized VAD and STT settings for fast response times
- **Echo Cancellation**: Built-in audio processing to prevent feedback loops
- **Custom Instructions**: Configurable AI personality and response guidelines
- **Web-based Interface**: No installation required for end users
- **Scalable Architecture**: Separate backend API and agent processes

## 🏗️ Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│                 │     │                 │     │                 │
│  Web Frontend   │────▶│  FastAPI        │────▶│  LiveKit Cloud  │
│  (HTML/JS)      │     │  Backend        │     │  Server         │
│                 │     │                 │     │                 │
└─────────────────┘     └─────────────────┘     └────────┬────────┘
                                                         │
                                                         ▼
                                                ┌─────────────────┐
                                                │                 │
                                                │  Voice Agent    │
                                                │  (Python)       │
                                                │                 │
                                                └─────────────────┘
```

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| **Frontend** | HTML5, JavaScript, LiveKit Client SDK |
| **Backend API** | FastAPI, Uvicorn, Python |
| **Voice Agent** | LiveKit Agents Framework (v1.3.x) |
| **Speech-to-Text** | OpenAI Whisper |
| **Language Model** | OpenAI GPT-4o-mini |
| **Text-to-Speech** | OpenAI TTS |
| **Voice Detection** | Silero VAD |
| **Real-time Communication** | LiveKit Cloud |

## 📋 Prerequisites

Before you begin, ensure you have:

- **Python 3.9+** installed
- **LiveKit Cloud Account** ([Sign up free](https://cloud.livekit.io))
- **OpenAI API Key** ([Get one here](https://platform.openai.com/api-keys))
- **Modern Web Browser** (Chrome, Firefox, Edge)

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/cooper-voice-agent.git
cd cooper-voice-agent
```

### 2. Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
# LiveKit Configuration
LIVEKIT_URL=wss://your-project.livekit.cloud
LIVEKIT_API_KEY=your_livekit_api_key
LIVEKIT_API_SECRET=your_livekit_api_secret

# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key
```

### 5. Start the Application

You need **two terminal windows**:

**Terminal 1 - Start Backend API:**
```bash
python backend.py
```
You should see:
```
🚀 Starting LiveKit Voice Agent API Server...
📍 API will be available at: http://localhost:8000
```

**Terminal 2 - Start Voice Agent:**
```bash
python agent.py dev
```
You should see:
```
🚀 LiveKit Voice Agent Starting...
✅ Agent registered and waiting for participants
```

### 6. Open the Frontend

Open `index.html` in your browser, or serve it locally:

```bash
# Option 1: Direct file open
# Just double-click index.html

# Option 2: Python HTTP server
python -m http.server 5500
# Then open: http://localhost:5500/index.html
```

### 7. Connect and Talk!

1. Enter your name
2. Click **"Connect & Start"**
3. Allow microphone access
4. Wait for the agent's greeting
5. Start speaking!

## 📁 Project Structure

```
cooper-voice-agent/
│
├── backend.py              # FastAPI server for token generation
├── agent.py                # LiveKit voice agent with AI logic
├── index.html              # Web-based user interface
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (create this)
├── .env.example            # Example environment file
├── .gitignore              # Git ignore rules
└── README.md               # This file
```

## 📖 API Documentation

### Backend Endpoints

#### `GET /`
Health check endpoint.

**Response:**
```json
{
  "status": "ok",
  "message": "LiveKit Voice Agent API is running",
  "livekit_url": "wss://your-project.livekit.cloud"
}
```

#### `POST /connect`
Create a room and get an access token.

**Request Body:**
```json
{
  "room_name": "voice-agent-room",
  "participant_name": "User"
}
```

**Response:**
```json
{
  "success": true,
  "token": "eyJhbGciOiJIUzI1NiIs...",
  "room_name": "voice-agent-room",
  "livekit_url": "wss://your-project.livekit.cloud",
  "message": "Connected! Agent will join automatically."
}
```

#### `GET /rooms`
List all active rooms.

**Response:**
```json
{
  "success": true,
  "rooms": [
    {
      "name": "voice-agent-room",
      "num_participants": 2,
      "creation_time": 1699999999
    }
  ]
}
```

## ⚙️ Configuration

### Agent Customization

Edit `agent.py` to customize the AI behavior:

```python
agent = Agent(
    instructions=(
        "You are a customer service agent for [Your Company]. "
        "Your ONLY role is to help users with questions about [Your Services]. "
        "Be friendly, professional, and concise. "
        # Add your custom instructions here
    )
)
```

### Voice Settings

Adjust voice parameters in `agent.py`:

```python
session = AgentSession(
    vad=silero.VAD.load(
        min_speech_duration=0.3,    # Faster speech detection
        min_silence_duration=0.5,   # Faster end-of-speech
    ),
    stt=openai.STT(language="en"),
    llm=openai.LLM(
        model="gpt-4o-mini",        # or "gpt-4o" for better quality
        temperature=0.5,            # Lower = more consistent
    ),
    tts=openai.TTS(
        voice="alloy",              # Options: alloy, echo, fable, onyx, nova, shimmer
        speed=1.1,                  # 0.25 to 4.0
    ),
)
```



#### "Agent not responding"
**Solutions:**
1. Ensure the agent is running: `python agent.py dev`
2. Check agent terminal for errors
3. Verify OpenAI API key is valid

#### "Echo/Double voice"
**Solution:** The frontend should NOT publish audio tracks. Remove any `room.localParticipant.publishTrack()` calls.

#### "Microphone not working"
**Solutions:**
1. Allow microphone permissions in browser
2. Use HTTPS or localhost (required for microphone access)
3. Check if another app is using the microphone

### Debug Mode

Enable verbose logging:

```python
# In agent.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Check LiveKit Connection

```bash
# Test LiveKit credentials
curl -X GET "https://your-project.livekit.cloud" \
  -H "Authorization: Bearer YOUR_API_KEY"
```

## 🧪 Testing

### Test Questions the Agent Will Answer:
- "What services does Cooper Technology offer?"
- "Can you help with voice AI integration?"
- "Tell me about your solutions"
- "How can I contact support?"

### Test Questions the Agent Will Decline:
- "What's the weather today?" → Polite redirect
- "Tell me a joke" → Redirect to services
- "Who won the game?" → Polite redirect

