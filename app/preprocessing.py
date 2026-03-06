import os
import subprocess
from pydub import AudioSegment

def extract_audio_from_video(video_path: str, output_path: str = None) -> str:
    """Extract audio from video file using FFmpeg, downsample to 16kHz mono."""
    if not output_path:
        base, _ = os.path.splitext(video_path)
        output_path = f"{base}.wav"

    try:
        # Run ffmpeg to extract audio: 1 channel, 16000Hz (required for Whisper)
        command = [
            "ffmpeg", "-i", video_path,
            "-vn", "-acodec", "pcm_s16le",
            "-ar", "16000", "-ac", "1",
            output_path, "-y", "-loglevel", "error"
        ]
        subprocess.run(command, check=True)
        return output_path
    except subprocess.CalledProcessError as e:
        print(f"Error extracting audio: {e}")
        raise RuntimeError("Failed to extract audio from video.")

def preprocess_audio(audio_path: str, output_path: str = None) -> str:
    """Ensure audio is 16kHz mono for Whisper processing."""
    if not output_path:
        base, ext = os.path.splitext(audio_path)
        if ext.lower() == ".wav":
            # Just append _processed to avoid overwrite if we don't want to
            output_path = f"{base}_processed.wav"
        else:
            output_path = f"{base}.wav"

    try:
        audio = AudioSegment.from_file(audio_path)
        audio = audio.set_frame_rate(16000).set_channels(1)
        audio.export(output_path, format="wav")
        return output_path
    except Exception as e:
        print(f"Error preprocessing audio: {e}")
        raise RuntimeError("Failed to preprocess audio file.")

def read_text_file(file_path: str) -> str:
    """Read a text or PDF file."""
    _, ext = os.path.splitext(file_path)
    if ext.lower() == ".pdf":
        return extract_text_from_pdf(file_path)
    
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    except UnicodeDecodeError:
        with open(file_path, "r", encoding="latin-1") as f:
            return f.read()

def extract_text_from_pdf(file_path: str) -> str:
    """Extract text from PDF using pypdf."""
    from pypdf import PdfReader
    try:
        with open(file_path, "rb") as f:
            reader = PdfReader(f)
            text = ""
            for page in reader.pages:
                text += (page.extract_text() or "") + "\n"
        return text
    except Exception as e:
        print(f"Error extracting PDF: {e}")
        raise RuntimeError(f"Failed to extract text from PDF: {str(e)}")
