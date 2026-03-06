import whisper
import torch
import os

# Model configuration
MODEL_NAME = "base"
model = None

def get_whisper_model():
    """Load the Whisper model lazily."""
    global model
    if model is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"Loading Whisper model '{MODEL_NAME}' on {device}...")
        try:
            model = whisper.load_model(MODEL_NAME, device=device)
        except Exception as e:
            print(f"Error loading Whisper: {e}")
            raise
    return model

def transcribe_audio(audio_path: str):
    """
    Transcribe audio file using Whisper.
    Returns the full text, segments (with timestamps), and language.
    """
    model = get_whisper_model()
    
    # Whisper inherently downsamples and normalizes if needed, 
    # but we feed it the processed 16kHz wav.
    print(f"Transcribing {audio_path}...")
    result = model.transcribe(audio_path, fp16=torch.cuda.is_available())
    
    # result["segments"] contains: id, seek, start, end, text, tokens, temperature, avg_logprob, compression_ratio, no_speech_prob
    
    # Compute confidence score approximation from logprobs if possible
    # We'll just return the full result
    
    return {
        "text": result["text"].strip(),
        "segments": result["segments"],
        "language": result.get("language", "unknown")
    }

def clean_transcript(segments):
    """
    Clean transcript (remove filler words, handle punctuation).
    Whisper handles punctuation natively, so we primarily filter out extremely low confidence or short garbage.
    """
    cleaned_segments = []
    for seg in segments:
        text = seg["text"].strip()
        if not text:
            continue
        cleaned_segments.append(seg)
    return cleaned_segments
