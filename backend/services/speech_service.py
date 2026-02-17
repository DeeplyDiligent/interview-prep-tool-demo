import os
import tempfile
import subprocess
import shutil
import glob
import azure.cognitiveservices.speech as speechsdk
from dotenv import load_dotenv

load_dotenv()

AZURE_SPEECH_KEY = os.getenv("AZURE_API_KEY")
AZURE_SPEECH_REGION = os.getenv("AZURE_SPEECH_REGION")


def find_ffmpeg():
    """Find ffmpeg executable, including in WinGet packages on Windows."""
    # Check if ffmpeg is already in PATH
    if shutil.which('ffmpeg'):
        return 'ffmpeg'
    
    # On Windows, check WinGet packages
    if os.name == 'nt':
        winget_packages = os.path.join(
            os.environ.get('LOCALAPPDATA', ''),
            'Microsoft', 'WinGet', 'Packages'
        )
        if os.path.exists(winget_packages):
            # Look for ffmpeg in WinGet packages
            pattern = os.path.join(winget_packages, '*ffmpeg*', '**', 'ffmpeg.exe')
            matches = glob.glob(pattern, recursive=True)
            if matches:
                return matches[0]
    
    return None


def get_speech_config():
    """Create and return Azure Speech SDK configuration."""
    speech_config = speechsdk.SpeechConfig(
        subscription=AZURE_SPEECH_KEY,
        region=AZURE_SPEECH_REGION
    )
    speech_config.speech_recognition_language = "en-US"
    return speech_config


def convert_to_wav(input_path: str, output_path: str) -> None:
    """Convert audio to WAV format (16kHz, mono, 16-bit PCM) using ffmpeg."""
    ffmpeg_path = find_ffmpeg()
    
    if not ffmpeg_path:
        raise Exception("ffmpeg not found. Please ensure ffmpeg is installed and in PATH.")
    
    try:
        # Use ffmpeg to convert to the format Azure Speech expects
        subprocess.run([
            ffmpeg_path,
            '-i', input_path,
            '-ar', '16000',  # 16kHz sample rate
            '-ac', '1',      # Mono
            '-sample_fmt', 's16',  # 16-bit
            '-y',            # Overwrite output
            output_path
        ], check=True, capture_output=True, text=True)
    except subprocess.CalledProcessError as e:
        raise Exception(f"Failed to convert audio format: {e.stderr}")


async def transcribe_audio(audio_data: bytes) -> str:
    """Transcribe audio data to text using Azure Speech Service."""
    input_file = None
    output_file = None
    
    try:
        # Save input audio to temporary file
        with tempfile.NamedTemporaryFile(suffix='.webm', delete=False) as temp_input:
            temp_input.write(audio_data)
            input_file = temp_input.name
        
        # Create output WAV file path
        output_file = tempfile.mktemp(suffix='.wav')
        
        # Convert to WAV format
        convert_to_wav(input_file, output_file)
        
        # Transcribe the WAV file
        speech_config = get_speech_config()
        audio_config = speechsdk.audio.AudioConfig(filename=output_file)
        speech_recognizer = speechsdk.SpeechRecognizer(
            speech_config=speech_config,
            audio_config=audio_config
        )
        
        result = speech_recognizer.recognize_once()
        
        if result.reason == speechsdk.ResultReason.RecognizedSpeech:
            return result.text
        elif result.reason == speechsdk.ResultReason.NoMatch:
            return ""
        elif result.reason == speechsdk.ResultReason.Canceled:
            cancellation = result.cancellation_details
            raise Exception(f"Speech recognition canceled: {cancellation.reason} - {cancellation.error_details}")
        
        return ""
    except Exception as e:
        raise Exception(f"Transcription failed: {str(e)}")
    finally:
        # Clean up temp files
        if input_file and os.path.exists(input_file):
            try:
                os.remove(input_file)
            except:
                pass
        if output_file and os.path.exists(output_file):
            try:
                os.remove(output_file)
            except:
                pass
