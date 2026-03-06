from typing import List, Dict

def chunk_transcript(segments: List[Dict], max_tokens: int = 800, overlap_percent: float = 0.15) -> List[Dict]:
    """
    Split transcript segments into chunks based on word/token count, preserving timestamps.
    Since we don't have the exact transformer tokenizer here, we estimate 1 token ≈ 0.75 words.
    """
    words_per_token = 0.75
    max_words = int(max_tokens * words_per_token)
    overlap_words = int(max_words * overlap_percent)
    
    chunks = []
    current_chunk = []
    current_word_count = 0
    current_start_time = None
    
    for i, seg in enumerate(segments):
        text = seg["text"]
        words = text.split()
        word_count = len(words)
        
        if current_start_time is None:
            current_start_time = seg["start"]
            
        current_chunk.append(seg)
        current_word_count += word_count
        
        if current_word_count >= max_words:
            # Finalize this chunk
            end_time = seg["end"]
            chunk_text = " ".join([s["text"].strip() for s in current_chunk])
            chunks.append({
                "text": chunk_text,
                "start": current_start_time,
                "end": end_time,
                "segments": current_chunk.copy()
            })
            
            # Start next chunk with overlap
            # Backtrack to satisfy overlap
            overlap_buffer = []
            overlap_count = 0
            for backtrack_seg in reversed(current_chunk):
                b_words = len(backtrack_seg["text"].split())
                if overlap_count + b_words > overlap_words and overlap_count > 0:
                    break
                overlap_buffer.insert(0, backtrack_seg)
                overlap_count += b_words
                
            current_chunk = overlap_buffer
            current_word_count = overlap_count
            current_start_time = overlap_buffer[0]["start"] if overlap_buffer else None

    # Handle the last chunk
    if current_chunk and current_word_count > (overlap_words if len(chunks) > 0 else 0):
        end_time = current_chunk[-1]["end"]
        chunk_text = " ".join([s["text"].strip() for s in current_chunk])
        chunks.append({
            "text": chunk_text,
            "start": current_start_time,
            "end": end_time,
            "segments": current_chunk
        })
        
    return chunks

def chunk_text(text: str, max_tokens: int = 1024, overlap_percent: float = 0.15) -> List[str]:
    """Fallback chunking for raw text files without timestamps."""
    words = text.split()
    max_words = int(max_tokens * 0.75)
    overlap_words = int(max_words * overlap_percent)
    stride = max_words - overlap_words
    
    chunks = []
    for i in range(0, len(words), stride):
        chunk_words = words[i:i + max_words]
        chunks.append(" ".join(chunk_words))
        
    return chunks
