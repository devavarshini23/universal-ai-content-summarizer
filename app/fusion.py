from typing import List, Dict, Union
from app.summarizer import summarize_text
import re

def remove_redundancy(sentences: List[str]) -> List[str]:
    """A basic redundancy removal based on exact duplication."""
    seen = set()
    cleaned = []
    for s in sentences:
        s_clean = s.strip().lower()
        if s_clean not in seen and s_clean:
            seen.add(s_clean)
            cleaned.append(s.strip())
    return cleaned

def clean_model_output(text: str) -> str:
    """Remove common prompt leakage and artifacts from model output."""
    if not text:
        return ""
    
    # Remove common prefix labels often echoed by the model with aggressive regex
    # Matches patterns like "Task: ...", "Context: ...", "Text File: ...", etc.
    patterns = [
        r"(?i)^(task|context|text file|video title|description|youtube url):\s*.*?(?:\n|$)",
        r"(?i)Task:\s*Summarize.*?(?:\n|$)",
        r"(?i)Context:\s*Text File:.*?(?:\n|$)",
        r"(?i)Summarize this in.*?[.!?]",
        r"(?i)Provide a.*?[.!?]",
        r"(?i)Briefly summarize.*?[.!?]",
        r"(?i)List \d+ to \d+.*?[.!?]"
    ]
    
    cleaned = text
    for p in patterns:
        cleaned = re.sub(p, "", cleaned)
    
    # Clean up artifacts like "Task:" appearing mid-sentence
    cleaned = re.sub(r"(?i)\btask:\s*", "", cleaned)
    cleaned = re.sub(r"(?i)\bcontext:\s*", "", cleaned)
    
    # Clean up double newlines and trailing/leading space
    cleaned = re.sub(r'\n\s*\n', '\n', cleaned)
    return cleaned.strip()

def fuse_summaries(chunk_summaries: List[Dict], final_model: str = "facebook/bart-large-cnn", context: str = "") -> Dict:
    """
    Combine all chunk summaries and run a second-pass summarization 
    to create a coherent final summary in different lengths and formats.
    """
    if not chunk_summaries:
        return {"short": "", "medium": "", "detailed": ""}
        
    combined_text = ""
    for c in chunk_summaries:
        combined_text += c["text"] + " "
        
    # Redundancy removal on sentences
    sentences = [s.strip() for s in combined_text.split('.') if s.strip()]
    unique_sentences = remove_redundancy(sentences)
    refined_text = ". ".join(unique_sentences) + "."
    
    # Clean context for model to avoid repeating it
    clean_ctx = context.split('\n')[0] if '\n' in context else context

    # --- SHORT SUMMARY (exactly 4-5 points) ---
    short_raw = summarize_text(refined_text, final_model, min_length=50, max_length=120, 
                               context=f"Context: {clean_ctx}\nTask: List 4 to 5 key points.")
    short_clean = clean_model_output(short_raw)
    
    # Parsing points
    s_points = [p.strip().lstrip('•-123456789. ') for p in short_clean.split('\n') if p.strip()]
    if not s_points or len(s_points) < 3:
        # Fallback split by sentence
        s_points = [p.strip() for p in short_clean.split('.') if len(p.strip()) > 10]
    
    short_summary = "\n".join([f"• {p}" for p in s_points[:5]])

    # --- MEDIUM SUMMARY (Intro Paragraph + 7-8 points) ---
    medium_para_raw = summarize_text(refined_text, final_model, min_length=40, max_length=100, 
                                    context=f"Context: {clean_ctx}\nTask: Summarize the topic in one concise paragraph.")
    medium_points_raw = summarize_text(refined_text, final_model, min_length=120, max_length=300, 
                                      context=f"Context: {clean_ctx}\nTask: Provide 7 to 8 informative bullet points.")
    
    m_para = clean_model_output(medium_para_raw)
    m_points_clean = clean_model_output(medium_points_raw)
    
    m_points = [p.strip().lstrip('•-123456789. ') for p in m_points_clean.split('\n') if p.strip()]
    if not m_points or len(m_points) < 5:
        m_points = [p.strip() for p in m_points_clean.split('.') if len(p.strip()) > 10]
        
    medium_summary = f"{m_para}\n\nKey Insights:\n" + "\n".join([f"• {p}" for p in m_points[:8]])

    # --- DETAILED SUMMARY (All important points, summarized) ---
    detailed_list = []
    # Use chunk summaries but make them abstractive points
    for i, chunk in enumerate(chunk_summaries):
        txt = clean_model_output(chunk["text"])
        if txt:
             # Just take first one or two sentences as a summarized point
             point = ". ".join([s.strip() for s in txt.split('.')[:2]]).strip()
             if point:
                detailed_list.append(f"• {point}.")

    if not detailed_list:
        detailed_summary = medium_summary
    else:
        detailed_summary = "Comprehensive Breakdown:\n\n" + "\n".join(detailed_list)

    return {
        "short": short_summary,
        "medium": medium_summary,
        "detailed": detailed_summary
    }
