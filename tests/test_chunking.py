import pytest
from app.chunking import chunk_transcript, chunk_text

def test_chunk_text():
    # 20 words total
    text = "The quick brown fox jumps over the lazy dog. " * 5 
    
    # Very small chunk size to force splits
    # max_tokens=10 means max_words = int(10 * 0.75) = 7
    # overlap = 15% of 7 = 1 word
    # stride = 6 words
    chunks = chunk_text(text, max_tokens=10, overlap_percent=0.15)
    
    # 20 words / 6 stride is about 4 chunks
    assert len(chunks) > 1, "Should have split into multiple chunks"
    
def test_chunk_transcript():
    segments = [
        {"id": 0, "start": 0.0, "end": 2.0, "text": "Hello world this is a test"}, # 6 words
        {"id": 1, "start": 2.0, "end": 4.0, "text": "Another sentence to chunk up"},  # 5 words
        {"id": 2, "start": 4.0, "end": 6.0, "text": "Will it overlap correctly"}       # 4 words
    ] # Total 15 words
    
    # max_tokens=12 => 9 words. overlap=0.15 => 1 word
    chunks = chunk_transcript(segments, max_tokens=12, overlap_percent=0.15)
    
    assert len(chunks) > 1, "Should have split the 15 words into chunks of max 9 words"
    assert chunks[0]["start"] == 0.0, "First chunk should start at 0.0"
    
    # Check if timestamps are properly retained
    assert all(c.get("start") is not None for c in chunks)
    assert all(c.get("end") is not None for c in chunks)
