# Interview Prep Tool

An AI-powered interview preparation tool that helps you practice common interview questions with real-time speech-to-text transcription and AI-generated feedback.

## Features

- 🎤 **Audio Recording**: Record your answers using your microphone
- 🗣️ **Speech-to-Text**: Real-time transcription using Azure Speech Services
- 🤖 **AI Feedback**: Get detailed critiques on your answers using Azure GPT-4O
- 📊 **Final Summary**: Comprehensive assessment with actionable recommendations
- 🔄 **Retry Option**: Practice multiple times to improve your skills

## Tech Stack

### Frontend
- React 18
- Vite
- Tailwind CSS
- Axios

### Backend
- Python FastAPI
- Azure Cognitive Services (Speech-to-Text)
- Azure OpenAI (GPT-4O)

## Prerequisites

- Node.js 18+ and npm
- Python 3.8+
- Azure account with:
  - Azure Speech Services
  - Azure OpenAI Service (GPT-4O deployment)

## Quick Start

Simply run the startup script from the project root:

```powershell
.\start.ps1
```

This will automatically:
- Start the backend server on `http://localhost:8000`
- Start the frontend server on `http://localhost:5173`
- Open both in separate terminal windows
- Install dependencies if not already installed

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

1. Open your browser and navigate to `http://localhost:5173`
2. Click "Start Interview" to begin
3. Read the question presented
4. Click "Start Recording" and answer the question
5. Click "Stop Recording" when finished
6. Review the AI-generated feedback
7. Continue through all 3 questions
8. Review your final summary with comprehensive feedback
9. Click "Start New Interview" to practice again

## Project Structure

```
interview-prep-tool/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── questions.py            # Interview questions database
│   ├── requirements.txt        # Python dependencies
│   ├── .env                    # Environment variables (Azure credentials)
│   └── services/
│       ├── speech_service.py   # Azure Speech-to-Text integration
│       └── llm_service.py      # Azure OpenAI GPT-4O integration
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

- `GET /api/questions` - Get 3 random interview questions
- `POST /api/transcribe` - Transcribe audio to text
- `POST /api/critique` - Get AI critique for an answer
- `POST /api/final-summary` - Generate final summary of all critiques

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
