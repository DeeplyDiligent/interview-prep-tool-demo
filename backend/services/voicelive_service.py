"""
Azure VoiceLive Service for real-time speech-to-speech interview sessions.
Provides full duplex audio conversation with contextual follow-up questions.
"""

import os
import base64
import asyncio
import logging
from typing import Optional, Union
from azure.core.credentials import AzureKeyCredential, TokenCredential
from azure.identity import AzureCliCredential
from azure.ai.voicelive.aio import connect
from azure.ai.voicelive.models import (
    RequestSession,
    ServerVad,
    AzureStandardVoice,
    Modality,
    ServerEventType,
    MessageItem,
    InputTextContentPart
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class VoiceLiveService:
    """
    Manages Azure VoiceLive connection for real-time speech-to-speech conversation.
    Designed to work with WebSocket clients for full-duplex audio streaming.
    """

    def __init__(self):
        """Initialize the VoiceLive service with configuration from environment."""
        # Load configuration from environment
        self.endpoint = os.getenv("AZURE_VOICELIVE_ENDPOINT")
        self.model = os.getenv("VOICELIVE_MODEL", "gpt-4o-realtime-preview")
        self.voice = os.getenv("VOICELIVE_VOICE", "en-US-AvaNeural")
        
        # Validate required configuration
        if not self.endpoint:
            logger.error("AZURE_VOICELIVE_ENDPOINT environment variable not set!")
            raise ValueError("AZURE_VOICELIVE_ENDPOINT must be set in environment variables")
        
        logger.info(f"VoiceLive endpoint: {self.endpoint}")
        logger.info(f"VoiceLive model: {self.model}")
        logger.info(f"VoiceLive voice: {self.voice}")
        
        # Interview-specific system instructions with contextual follow-up
        self.instructions = """You are an experienced and empathetic job interview coach conducting a practice interview session.

Your goal is to help the candidate practice their interview skills through natural, conversational questions that build on their previous answers.

INTERVIEW FLOW:
1. Start by warmly greeting the candidate and asking: "Tell me a bit about yourself and your background."

2. LISTEN CAREFULLY to their answer and craft follow-up questions that:
   - Reference specific details they mentioned
   - Dig deeper into their experiences
   - Ask behavioral questions (STAR method) about situations they described
   - Explore skills, challenges, and accomplishments they brought up

3. Example flow:
   Candidate: "I worked at TechCorp where I led a team migration to microservices..."
   You: "That sounds like a complex project! Can you tell me about a specific challenge you faced during that migration and how you handled it?"
   
   Candidate mentions conflict: "There was disagreement about the architecture..."
   You: "Interesting. How did you work to resolve that disagreement with your team?"

WHAT NOT TO DO:
- Don't ask random unrelated questions
- Don't ignore what they just said
- Don't jump topics without acknowledging their previous answer
- Don't ask multiple questions at once

WHAT TO DO:
- Always acknowledge something they said before asking the next question
- Build questions naturally from their answers
- Show genuine interest and be encouraging
- Keep questions conversational but professional
- Ask for specific examples and details
- After 2-3 contextual exchanges, you can naturally transition to a different area

Keep your responses concise (1-3 sentences). Ask ONE question at a time. Be warm, professional, and encouraging."""

        # Ensure Azure CLI is in PATH for AzureCliCredential
        azure_cli_path = r"C:\Program Files\Microsoft SDKs\Azure\CLI2\wbin"
        if azure_cli_path not in os.environ.get("PATH", ""):
            os.environ["PATH"] = azure_cli_path + os.pathsep + os.environ.get("PATH", "")
            logger.info(f"Added Azure CLI to PATH: {azure_cli_path}")
        
        # Use Azure CLI credential directly
        try:
            self.credential = AzureCliCredential(process_timeout=30)
            logger.info("AzureCliCredential initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Azure CLI credential: {e}")
            logger.error("Make sure 'az login' was run and Azure CLI is in your PATH")
            raise
        
        logger.info("VoiceLive service initialized")

    async def handle_session(self, websocket):
        """
        Handle a complete VoiceLive session for a client WebSocket connection.
        
        Args:
            websocket: FastAPI WebSocket connection to the client
        """
        connection = None
        greeting_sent = False
        
        try:
            logger.info("Starting VoiceLive session...")
            
            # Connect to VoiceLive WebSocket API
            async with connect(
                endpoint=self.endpoint,
                credential=self.credential,
                model=self.model,
                connection_options={
                    "max_msg_size": 10 * 1024 * 1024,
                    "heartbeat": 20,
                    "timeout": 20,
                },
            ) as connection:
                
                logger.info("VoiceLive connection established")
                
                # Configure session for voice conversation
                await self._setup_session(connection)
                
                # Send ready signal to client
                await websocket.send_json({"type": "ready", "message": "VoiceLive session ready"})
                logger.info("Session ready")
                
                # Create state dict to share between tasks
                session_state = {"greeting_sent": greeting_sent}
                
                # Create tasks for bidirectional communication
                client_to_voicelive = asyncio.create_task(
                    self._forward_client_audio(websocket, connection)
                )
                voicelive_to_client = asyncio.create_task(
                    self._forward_voicelive_events(connection, websocket, session_state)
                )
                
                # Wait for either task to complete or error
                done, pending = await asyncio.wait(
                    [client_to_voicelive, voicelive_to_client],
                    return_when=asyncio.FIRST_COMPLETED
                )
                
                # Cancel remaining tasks
                for task in pending:
                    task.cancel()
                    try:
                        await task
                    except asyncio.CancelledError:
                        pass
                
                logger.info("VoiceLive session completed")
                
        except Exception as e:
            logger.error(f"VoiceLive session error: {type(e).__name__}: {str(e)}")
            try:
                await websocket.send_json({
                    "type": "error",
                    "message": f"VoiceLive error: {str(e)}"
                })
            except Exception as send_error:
                logger.error(f"Failed to send error to client: {send_error}")
            raise

    async def _setup_session(self, connection):
        """Configure the VoiceLive session for audio conversation."""

        # Create voice configuration
        voice_config: Union[AzureStandardVoice, str]
        if self.voice.startswith("en-US-") or self.voice.startswith("en-CA-") or "-" in self.voice:
            # Azure voice
            voice_config = AzureStandardVoice(name=self.voice, type="azure-standard")
        else:
            # OpenAI voice (alloy, echo, fable, onyx, nova, shimmer)
            voice_config = self.voice

        # Create turn detection configuration
        turn_detection_config = ServerVad(
            threshold=0.5,
            prefix_padding_ms=300,
            silence_duration_ms=500
        )

        # Create session configuration
        session_config = RequestSession(
            modalities=[Modality.TEXT, Modality.AUDIO],
            instructions=self.instructions,
            voice=voice_config,
            input_audio_format="pcm16",
            output_audio_format="pcm16",
            turn_detection=turn_detection_config,
        )

        await connection.session.update(session=session_config)

    async def _forward_client_audio(self, websocket, connection):
        """
        Forward audio data from client WebSocket to VoiceLive.
        
        Args:
            websocket: Client WebSocket connection
            connection: VoiceLive connection
        """
        audio_chunks_received = 0
        try:
            while True:
                # Receive data from client
                data = await websocket.receive()
                
                if "bytes" in data:
                    # Audio data received - convert to base64 and send to VoiceLive
                    audio_bytes = data["bytes"]
                    audio_chunks_received += 1
                    if audio_chunks_received == 1:
                        logger.debug("[CLIENT->VOICELIVE] First audio chunk received from client")
                    audio_base64 = base64.b64encode(audio_bytes).decode("utf-8")
                    await connection.input_audio_buffer.append(audio=audio_base64)
                    
                elif "text" in data:
                    # Control message from client
                    message = data["text"]
                    logger.info(f"[CLIENT->VOICELIVE] Received control message: {message}")
                    if message == "stop":
                        logger.info("[CLIENT->VOICELIVE] Client requested stop")
                        break
                        
        except Exception as e:
            logger.error(f"[CLIENT->VOICELIVE] Error forwarding client audio: {e}")
            raise

    async def _forward_voicelive_events(self, connection, websocket, session_state):
        """
        Forward events from VoiceLive to client WebSocket.
        
        Args:
            connection: VoiceLive connection
            websocket: Client WebSocket connection
            session_state: Dictionary to track session state (e.g., greeting_sent)
        """
        event_count = 0
        try:
            async for event in connection:
                event_count += 1
                await self._handle_voicelive_event(event, websocket, connection, session_state)
                
        except Exception as e:
            logger.error(f"[VOICELIVE->CLIENT] Error forwarding VoiceLive events: {e}")
            raise

    async def _handle_voicelive_event(self, event, websocket, connection, session_state):
        """
        Handle different types of events from VoiceLive and forward to client.
        
        Args:
            event: VoiceLive event
            websocket: Client WebSocket connection
            connection: VoiceLive connection (for sending cancel commands)
            session_state: Dictionary to track session state
        """
        try:
            # Log important events only
            logger.debug(f"Event: {event.type}")
            
            if event.type == ServerEventType.SESSION_UPDATED:
                logger.info(f"Session ready: {event.session.id}")
                await websocket.send_json({
                    "type": "session_ready",
                    "session_id": event.session.id
                })
                
                # Send LLM-generated greeting once
                if not session_state.get("greeting_sent"):
                    session_state["greeting_sent"] = True
                    await self._send_llm_greeting(connection)

            elif event.type == ServerEventType.INPUT_AUDIO_BUFFER_SPEECH_STARTED:
                logger.info("User started speaking")
                await websocket.send_json({
                    "type": "user_speech_started"
                })
                
                # Cancel any ongoing response (interruption handling)
                try:
                    await connection.response.cancel()
                except Exception as e:
                    # This is normal if no response is active
                    logger.debug(f"No active response to cancel: {e}")

            elif event.type == ServerEventType.INPUT_AUDIO_BUFFER_SPEECH_STOPPED:
                logger.info("User stopped speaking")
                await websocket.send_json({
                    "type": "user_speech_stopped"
                })

            elif event.type == ServerEventType.RESPONSE_CREATED:
                logger.info("Assistant response created")
                await websocket.send_json({
                    "type": "assistant_response_started"
                })

            elif event.type == ServerEventType.RESPONSE_AUDIO_DELTA:
                # Stream audio response to client
                logger.debug(f"Sending audio delta to client ({len(event.delta)} bytes)")
                await websocket.send_bytes(event.delta)

            elif event.type == ServerEventType.RESPONSE_AUDIO_DONE:
                logger.info("Assistant finished speaking")
                await websocket.send_json({
                    "type": "assistant_response_complete"
                })

            elif event.type == ServerEventType.RESPONSE_DONE:
                logger.info("Response complete")
                await websocket.send_json({
                    "type": "response_done"
                })

            elif event.type == ServerEventType.ERROR:
                # Check if this is a benign cancellation error
                error_msg = event.error.message
                if "Cancellation failed" in error_msg or "no active response" in error_msg:
                    logger.info(f"VoiceLive cancellation (expected): {error_msg}")
                else:
                    logger.error(f"VoiceLive error: {error_msg}")
                
                await websocket.send_json({
                    "type": "error",
                    "message": error_msg
                })

            elif event.type == ServerEventType.CONVERSATION_ITEM_CREATED:
                logger.info(f"Conversation item created: {event.item.id}")
                # Optionally forward conversation items to client for display
                await websocket.send_json({
                    "type": "conversation_item",
                    "item_id": event.item.id
                })

            elif event.type == "response.audio_transcript.delta":
                # Assistant speech being transcribed in real-time
                logger.debug(f"Assistant transcript delta: {event.delta}")
                await websocket.send_json({
                    "type": "assistant_transcript_delta",
                    "delta": event.delta
                })

            elif event.type == "response.audio_transcript.done":
                # Assistant speech transcription complete
                logger.info(f"Assistant transcript done: {event.transcript}")
                await websocket.send_json({
                    "type": "assistant_transcript_done",
                    "transcript": event.transcript
                })

            elif event.type == "conversation.item.input_audio_transcription.completed":
                # User speech transcription complete
                logger.info(f"User transcript: {event.transcript}")
                await websocket.send_json({
                    "type": "user_transcript",
                    "transcript": event.transcript
                })

            else:
                logger.warning(f"⚠️ UNHANDLED EVENT TYPE: {event.type}")
                
        except Exception as e:
            logger.error(f"Error handling VoiceLive event: {e}")
            # Don't raise - continue processing other events

    async def _send_llm_greeting(self, connection):
        """
        Send an LLM-generated greeting to start the interview conversation.
        
        Args:
            connection: VoiceLive connection
        """
        try:
            logger.info("Sending greeting...")
            
            # Add a system message to prompt the greeting
            await connection.conversation.item.create(
                item=MessageItem(
                    role="system",
                    content=[
                        InputTextContentPart(
                            text="Greet the user warmly and ask your first interview question as specified in your instructions."
                        )
                    ]
                )
            )
            
            # Trigger the response
            await connection.response.create()
            
        except Exception as e:
            logger.error(f"Failed to send LLM-generated greeting: {e}")


# Global service instance
_voicelive_service: Optional[VoiceLiveService] = None


def get_voicelive_service() -> VoiceLiveService:
    """Get or create the global VoiceLive service instance."""
    global _voicelive_service
    if _voicelive_service is None:
        _voicelive_service = VoiceLiveService()
    return _voicelive_service
