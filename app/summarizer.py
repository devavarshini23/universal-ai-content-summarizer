import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

# Global models cache
pipelines = {}

def load_summarization_model(model_name: str = "facebook/bart-large-cnn"):
    """Load model lazily based on name."""
    if model_name in pipelines:
        return pipelines[model_name]
    
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Loading summarization model '{model_name}' on {device}...")
    
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSeq2SeqLM.from_pretrained(model_name).to(device)
    
    pipelines[model_name] = (tokenizer, model, device)
    return pipelines[model_name]

def summarize_text(text: str, model_name: str = "facebook/bart-large-cnn", min_length: int = 30, max_length: int = 200, context: str = "") -> str:
    """Summarize a single text chunk with optional context."""
    if not text.strip():
        return ""
        
    tokenizer, model, device = load_summarization_model(model_name)
    
    # Prepend context to help the model stay relevant
    input_text = f"{context}\n\nContent: {text}" if context else text
    inputs = tokenizer(input_text, max_length=1024, return_tensors="pt", truncation=True).to(device)
    
    # Generate Summary
    summary_ids = model.generate(
        inputs["input_ids"],
        num_beams=4,
        min_length=min_length,
        max_length=max_length,
        early_stopping=True,
        temperature=1.0
    )
    
    summary = tokenizer.decode(summary_ids[0], skip_special_tokens=True)
    return summary

def summarize_chunks(chunks, model_name: str = "facebook/bart-large-cnn", context: str = ""):
    """Summarize list of chunks (with or without timestamps) with context."""
    summarized_chunks = []
    for chunk in chunks:
        if isinstance(chunk, dict):
            # Dict with text, start, end
            chunk_summary = summarize_text(chunk["text"], model_name, context=context)
            summarized_chunks.append({
                "text": chunk_summary,
                "start": chunk.get("start"),
                "end": chunk.get("end"),
                "original_text": chunk["text"]
            })
        else:
            # Plain string
            chunk_summary = summarize_text(chunk, model_name, context=context)
            summarized_chunks.append({
                "text": chunk_summary,
                "original_text": chunk
            })
            
    return summarized_chunks
