import pytest
from app.fusion import remove_redundancy, fuse_summaries
from unittest.mock import patch

def test_remove_redundancy():
    sentences = [
        "This is a test sentence.",
        "This is another sentence.",
        "this is a test sentence.",
        "This is A Test Sentence.",
        "Unique sentence here."
    ]
    
    cleaned = remove_redundancy(sentences)
    assert len(cleaned) == 3
    assert cleaned == ["This is a test sentence.", "This is another sentence.", "Unique sentence here."]

@patch('app.fusion.summarize_text')
def test_fuse_summaries(mock_summarize):
    mock_summarize.return_value = "Mocked summary"
    
    chunk_summaries = [
        {"text": "Chunk one summary.", "start": 0.0, "end": 10.0},
        {"text": "Chunk two summary.", "start": 10.0, "end": 20.0},
        {"text": "Chunk one summary.", "start": 20.0, "end": 30.0}
    ]
    
    result = fuse_summaries(chunk_summaries)
    
    assert result["short"] == "Mocked summary"
    assert result["medium"] == "Mocked summary"
    # Detailed shouldn't have exact duplicate sentences because of remove_redundancy
    assert "Chunk one summary." in result["detailed"]
    # Timestamps should be equal to the chunks passed
    assert result["timestamps"] == chunk_summaries
