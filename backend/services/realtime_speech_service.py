import os
import asyncio
import azure.cognitiveservices.speech as speechsdk
from dotenv import load_dotenv

load_dotenv()

AZURE_SPEECH_KEY = os.getenv("AZURE_API_KEY")
AZURE_SPEECH_REGION = os.getenv("AZURE_SPEECH_REGION")


class RealtimeTranscriber:
    """Real-time speech transcription using Azure Speech Service."""
    
    def __init__(self):
        self.speech_config = speechsdk.SpeechConfig(
            subscription=AZURE_SPEECH_KEY,
            region=AZURE_SPEECH_REGION
        )
        self.speech_config.speech_recognition_language = "en-US"
        self.recognizer = None
        self.transcript = ""
        self.is_recognizing = False
        self.push_stream = None
        self.loop = None
        
    async def start_continuous_recognition(self, websocket):
        """Start continuous recognition and stream results to websocket."""
        
        # Store event loop reference
        self.loop = asyncio.get_event_loop()
        
        # Create push stream for audio with proper format
        # Browser will send 48kHz mono Float32, but we need 16kHz 16-bit PCM
        stream_format = speechsdk.audio.AudioStreamFormat(
            samples_per_second=16000,
            bits_per_sample=16,
            channels=1
        )
        self.push_stream = speechsdk.audio.PushAudioInputStream(stream_format)
        audio_config = speechsdk.audio.AudioConfig(stream=self.push_stream)
        
        self.recognizer = speechsdk.SpeechRecognizer(
            speech_config=self.speech_config,
            audio_config=audio_config
        )
        
        # Set up event handlers
        def on_recognizing(evt):
            if evt.result.reason == speechsdk.ResultReason.RecognizingSpeech:
                # Schedule coroutine on the event loop
                if self.loop:
                    asyncio.run_coroutine_threadsafe(
                        websocket.send_json({
                            "type": "interim",
                            "text": evt.result.text
                        }),
                        self.loop
                    )
        
        def on_recognized(evt):
            if evt.result.reason == speechsdk.ResultReason.RecognizedSpeech:
                self.transcript += evt.result.text + " "
                # Schedule coroutine on the event loop
                if self.loop:
                    asyncio.run_coroutine_threadsafe(
                        websocket.send_json({
                            "type": "final",
                            "text": evt.result.text,
                            "full_transcript": self.transcript.strip()
                        }),
                        self.loop
                    )
        
        def on_canceled(evt):
            print(f"Recognition canceled: {evt.result.cancellation_details.reason}")
            if evt.result.cancellation_details.reason == speechsdk.CancellationReason.Error:
                print(f"Error details: {evt.result.cancellation_details.error_details}")
                # Schedule coroutine on the event loop
                if self.loop:
                    asyncio.run_coroutine_threadsafe(
                        websocket.send_json({
                            "type": "error",
                            "message": evt.result.cancellation_details.error_details
                        }),
                        self.loop
                    )
        
        self.recognizer.recognizing.connect(on_recognizing)
        self.recognizer.recognized.connect(on_recognized)
        self.recognizer.canceled.connect(on_canceled)
        
        # Start continuous recognition
        self.recognizer.start_continuous_recognition()
        self.is_recognizing = True
        
        return self.push_stream
    
    def write_audio(self, pcm_data: bytes):
        """Write PCM audio data to the stream."""
        try:
            if self.push_stream and pcm_data:
                self.push_stream.write(pcm_data)
        except Exception as e:
            print(f"Error writing audio: {e}")
    
    def stop_continuous_recognition(self):
        """Stop continuous recognition."""
        if self.push_stream:
            self.push_stream.close()
        if self.recognizer:
            self.recognizer.stop_continuous_recognition()
            self.is_recognizing = False
        self.loop = None
    
    def get_transcript(self):
        """Get the full transcript."""
        return self.transcript.strip()
    
    def reset(self):
        """Reset the transcriber."""
        self.transcript = ""
        self.is_recognizing = False
        self.loop = None
