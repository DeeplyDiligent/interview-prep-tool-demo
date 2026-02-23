from fastapi import FastAPI, UploadFile, File, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List
import logging
import asyncio
import os

from questions import get_random_questions
from services.speech_service import transcribe_audio
from services.llm_service import critique_answer, generate_final_summary
from services.realtime_speech_service import RealtimeTranscriber
from services.voicelive_service import get_voicelive_service

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Interview Prep Tool API")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins in production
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


class Message(BaseModel):
    role: str
    content: str
    

class AnalyseConversationRequest(BaseModel):
    messages: List[Message]


@app.get("/api/health")
async def health():
    """Health check endpoint."""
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


@app.post("/api/analyse-conversation")
async def analyse_conversation(request: AnalyseConversationRequest):
    """Analyze the interview conversation and provide comprehensive feedback."""
    try:
        from services.llm_service import analyse_interview_conversation
        analysis = await analyse_interview_conversation(request.messages)
        return {"analysis": analysis}
    except Exception as e:
        logger.error(f"Error analyzing conversation: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.websocket("/api/transcribe-realtime")
async def transcribe_realtime(websocket: WebSocket):
    """Real-time speech transcription via WebSocket."""
    await websocket.accept()
    
    transcriber = RealtimeTranscriber()
    
    try:
        # Send ready signal
        await websocket.send_json({"type": "ready"})
        
        # Start continuous recognition
        await transcriber.start_continuous_recognition(websocket)
        
        # Receive audio chunks from client
        while True:
            try:
                data = await websocket.receive()
                
                if "bytes" in data:
                    # Audio data received - convert and write
                    audio_chunk = data["bytes"]
                    transcriber.write_audio(audio_chunk)
                    
                elif "text" in data:
                    # Control message
                    message = data["text"]
                    if message == "stop":
                        # Client stopped recording
                        transcriber.stop_continuous_recognition()
                        
                        # Wait a bit for final recognition
                        await asyncio.sleep(0.5)
                        
                        # Send final transcript
                        final_transcript = transcriber.get_transcript()
                        await websocket.send_json({
                            "type": "complete",
                            "full_transcript": final_transcript
                        })
                        break
                        
            except WebSocketDisconnect:
                logger.info("WebSocket disconnected")
                break
                
    except Exception as e:
        logger.error(f"Error in real-time transcription: {str(e)}")
        await websocket.send_json({
            "type": "error",
            "message": str(e)
        })
    finally:
        transcriber.stop_continuous_recognition()
        try:
            await websocket.close()
        except:
            pass


@app.websocket("/api/voicelive")
async def voicelive_interview(websocket: WebSocket):
    """
    Full-duplex speech-to-speech interview session using Azure VoiceLive.
    Provides contextual follow-up questions based on user responses.
    """
    await websocket.accept()
    
    try:
        voicelive_service = get_voicelive_service()
        await voicelive_service.handle_session(websocket)
        
    except WebSocketDisconnect:
        logger.info("VoiceLive WebSocket disconnected")
    except Exception as e:
        logger.error(f"Error in VoiceLive session: {str(e)}")
        try:
            await websocket.send_json({
                "type": "error",
                "message": str(e)
            })
        except:
            pass
    finally:
        try:
            await websocket.close()
        except:
            pass


# Mount static files for production build
static_dir = os.path.join(os.path.dirname(__file__), "..", "frontend", "dist")
if os.path.exists(static_dir):
    # Mount static assets (CSS, JS, etc.)
    app.mount("/assets", StaticFiles(directory=os.path.join(static_dir, "assets")), name="assets")
    
    # Root route - serve index.html
    @app.get("/")
    async def serve_root():
        """Serve the React SPA root."""
        index_path = os.path.join(static_dir, "index.html")
        if os.path.exists(index_path):
            return FileResponse(index_path, headers={"Cache-Control": "no-cache, no-store, must-revalidate"})
        return {"message": "Frontend not built. Run build.ps1 first."}
    
    # Catch-all route for SPA (must be last)
    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        """Serve the React SPA for all non-API routes."""
        # Skip API routes
        if full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="Not found")
        # Return index.html for any other route
        index_path = os.path.join(static_dir, "index.html")
        if os.path.exists(index_path):
            return FileResponse(index_path, headers={"Cache-Control": "no-cache, no-store, must-revalidate"})
        raise HTTPException(status_code=404, detail="Not found")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
