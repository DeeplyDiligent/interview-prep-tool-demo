from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import logging

from questions import get_random_questions
from services.speech_service import transcribe_audio
from services.llm_service import critique_answer, generate_final_summary

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Interview Prep Tool API")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class QuestionResponse(BaseModel):
    questions: List[str]


class TranscriptionRequest(BaseModel):
    question_index: int


class CritiqueRequest(BaseModel):
    question: str
    answer: str


class CritiqueData(BaseModel):
    question: str
    answer: str
    critique: str


class FinalSummaryRequest(BaseModel):
    critiques: List[CritiqueData]


@app.get("/")
async def root():
    """Root endpoint."""
    return {"message": "Interview Prep Tool API", "status": "running"}


@app.get("/api/questions", response_model=QuestionResponse)
async def get_questions():
    """Get 3 random interview questions."""
    try:
        questions = get_random_questions(3)
        return {"questions": questions}
    except Exception as e:
        logger.error(f"Error getting questions: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/transcribe")
async def transcribe(audio: UploadFile = File(...)):
    """Transcribe audio file to text using Azure Speech Service."""
    try:
        # Read audio file
        audio_data = await audio.read()
        
        # Transcribe
        transcript = await transcribe_audio(audio_data)
        
        return {"transcript": transcript}
    except Exception as e:
        logger.error(f"Error transcribing audio: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/critique")
async def critique(request: CritiqueRequest):
    """Get AI critique of an interview answer."""
    try:
        critique_text = await critique_answer(request.question, request.answer)
        return {"critique": critique_text}
    except Exception as e:
        logger.error(f"Error generating critique: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/final-summary")
async def final_summary(request: FinalSummaryRequest):
    """Generate final summary of all critiques."""
    try:
        critiques_list = [c.dict() for c in request.critiques]
        summary = await generate_final_summary(critiques_list)
        return {"summary": summary}
    except Exception as e:
        logger.error(f"Error generating final summary: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
