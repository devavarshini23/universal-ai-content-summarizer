import pytest
from unittest.mock import patch, MagicMock
from app.preprocessing import extract_audio_from_video

@patch('app.preprocessing.subprocess.run')
def test_extract_audio_from_video_success(mock_run):
    # Mock successful ffmpeg extraction
    mock_run.return_value = MagicMock(returncode=0)
    
    video_file = "test_video.mp4"
    output = extract_audio_from_video(video_file)
    
    assert output == "test_video.wav", "Should deduce correct output name"
    mock_run.assert_called_once()
    assert "ffmpeg" in mock_run.call_args[0][0]
    assert "-ar" in mock_run.call_args[0][0]
    assert "16000" in mock_run.call_args[0][0]
