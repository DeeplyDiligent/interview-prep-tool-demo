# Interview Prep Tool

An AI-powered interview preparation tool that provides real-time, conversational interview practice with contextual follow-up questions - just like a real interview!

## Features

- 🎤 **Real-Time Voice Conversation**: Full-duplex speech-to-speech interview using Azure VoiceLive
- 🗣️ **Contextual Follow-ups**: AI asks intelligent follow-up questions based on your previous answers
- 🤖 **Natural Interview Flow**: Conversational experience that mimics real interviews
- 💬 **Chat Interface**: Modern, chat-like UI that shows the conversation flow
- 🔄 **Practice Mode**: Practice as many times as you like to improve your skills

## Tech Stack

### Frontend
- React 18
- Vite
- Tailwind CSS
- Web Audio API (for audio processing)

### Backend
- Python FastAPI
- Azure VoiceLive (Speech-to-Speech with GPT-4O Realtime)
- Azure Cognitive Services (Speech-to-Text - legacy mode)
- Azure OpenAI (GPT-4O - legacy mode)

## Prerequisites

- Node.js 18+ and npm
- Python 3.8+
- Azure account with:
  - Azure VoiceLive / GPT-4O Realtime Preview access
  - Azure Authentication configured (DefaultAzureCredential)
  
**Note**: The new VoiceLive mode uses DefaultAzureCredential for authentication. Make sure you're logged in with Azure CLI or have appropriate credentials configured.

## Quick Start

### Development Mode

Simply run the startup script from the project root:

```powershell
.\start.ps1
```

This will automatically:
- Start the backend server on `http://localhost:8000`
- Start the frontend server on `http://localhost:5173`
- Open both in separate terminal windows
- Install dependencies if not already installed

### Production Mode

To build and run the production version:

1. Build the frontend:
```powershell
.\build.ps1
```

2. Start the production server:
```powershell
.\start-prod.ps1
```

The production server will serve the built frontend and API on `http://localhost:8000`

---

## Manual Installation (Alternative)

If you prefer to run the servers manually, follow these steps:

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
```

3. Activate the virtual environment:
   - Windows: `venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`

4. Install dependencies:
```bash
pip install -r requirements.txt
```

5. The `.env` file is already configured with your Azure credentials.

6. Start the backend server:
```bash
python main.py
```

The backend will run on `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

The frontend will run on `http://localhost:5173`

---

## Usage

1. **Login to Azure**: Make sure you're authenticated with Azure CLI:
   ```bash
   az login
   ```

2. Open your browser and navigate to `http://localhost:5173`

3. Click "Start Interview" to begin the real-time voice interview

4. The AI interviewer will greet you and ask: "Tell me a bit about yourself and your background"

5. Speak naturally into your microphone - the AI will listen and respond

6. The interviewer will ask contextual follow-up questions based on your answers

7. Click "End Interview" when you're ready to finish

8. Start a new session anytime to practice more!

## Environment Variables

### Backend (.env in backend/ directory)

For the new VoiceLive mode (recommended):
```env
# Azure VoiceLive / GPT-4O Realtime Configuration
AZURE_VOICELIVE_ENDPOINT=wss://YOUR_ENDPOINT.openai.azure.com/openai/realtime
VOICELIVE_MODEL=gpt-4o-realtime-preview
VOICELIVE_VOICE=en-US-AvaNeural

# Authentication via DefaultAzureCredential (Azure CLI login)
# No API key needed - uses your Azure login credentials
```

For legacy mode (speech + LLM separately):
```env
# Azure Speech Service
SPEECH_KEY=your_speech_key
SPEECH_REGION=your_region

# Azure OpenAI Service
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_KEY=your_openai_key
AZURE_OPENAI_DEPLOYMENT=gpt-4o
```

### Frontend (.env in frontend/ directory)
```env
VITE_API_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000
```

## Project Structure

```
interview-prep-tool/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── questions.py            # Interview questions database
│   ├── requirements.txt        # Python dependencies
│   ├── .env                    # Environment variables (Azure credentials)
│   └── services/
│       ├── voicelive_service.py      # Azure VoiceLive integration (NEW!)
│       ├── speech_service.py         # Azure Speech-to-Text (legacy)
│       ├── llm_service.py            # Azure OpenAI GPT-4O (legacy)
│       └── realtime_speech_service.py # Real-time transcription (legacy)
└── frontend/
    ├── src/
    │   ├── App.jsx             # Main app component
    │   ├── main.jsx            # React entry point
    │   ├── style.css           # Tailwind CSS imports
    │   └── components/
    │       └── InterviewSession.jsx  # Main interview component
    ├── index.html              # HTML entry point
    ├── vite.config.js          # Vite configuration
    ├── package.json            # Node dependencies
    └── .env                    # Environment variables
```

## API Endpoints

### REST Endpoints (Legacy Mode)
- `GET /api/health` - Health check endpoint
- `GET /api/questions` - Get 3 random interview questions
- `POST /api/transcribe` - Transcribe audio to text
- `POST /api/critique` - Get AI critique for an answer
- `POST /api/final-summary` - Generate final summary of all critiques

### WebSocket Endpoints
- `WS /api/voicelive` - **NEW!** Full-duplex speech-to-speech interview with contextual follow-ups
- `WS /api/transcribe-realtime` - Real-time audio transcription (legacy mode)

## Security Notes

⚠️ **Important**: The `.env` files contain sensitive API keys. In a production environment:
- Never commit `.env` files to version control
- Use environment variables or secure secret management
- Rotate API keys regularly
- Implement proper authentication and rate limiting

## Troubleshooting

### Microphone Access
- Ensure your browser has permission to access the microphone
- Check browser settings if recording doesn't work

### CORS Issues
- Make sure both backend (port 8000) and frontend (port 5173) are running
- Check that the API URL in frontend/.env matches the backend URL

### Azure Services
- Verify your Azure credentials are correct in backend/.env
- Ensure your Azure subscription is active
- Check Azure resource region settings

## License

MIT
