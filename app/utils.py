import os
import uuid
import yt_dlp
from typing import Optional

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

def generate_unique_filename(ext: str) -> str:
    """Generate a unique filename to prevent collisions."""
    return f"{uuid.uuid4().hex}.{ext}"

def save_uploaded_file(file_content: bytes, filename: str) -> str:
    """Save an uploaded file with a strictly safe name (hex)."""
    _, ext = os.path.splitext(filename)
    # Use only hex to avoids Errno 22 on Windows due to spaces/special characters
    safe_filename = f"{uuid.uuid4().hex}{ext.lower()}"
    file_path = os.path.abspath(os.path.join(UPLOAD_DIR, safe_filename))
    
    with open(file_path, "wb") as f:
        f.write(file_content)
    return file_path

def download_youtube_audio(url: str) -> tuple[Optional[str], Optional[dict]]:
    """Download audio from YouTube and return (file_path, metadata)."""
    filename_hex = uuid.uuid4().hex
    # Explicitly ensure directories exist
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    
    # Check if ffmpeg is available in the path set by static_ffmpeg
    import shutil
    ffmpeg_path = shutil.which("ffmpeg")

    # Prepend protocol if missing (common in user input)
    if url.startswith("www."):
        url = "https://" + url
    elif not url.startswith("http"):
        # Default to YouTube if it looks like an ID, else just prepend https://
        url = "https://www.youtube.com/watch?v=" + url if len(url) == 11 else "https://" + url

    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': os.path.abspath(os.path.join(UPLOAD_DIR, f'{filename_hex}.%(ext)s')),
        'restrictfilenames': True,  # Avoid characters that cause Errno 22 on Windows
        'nopart': True,             # Avoid .part files which can cause issues
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'quiet': True,
        'no_warnings': True,
    }
    
    if ffmpeg_path:
        ydl_opts['ffmpeg_location'] = ffmpeg_path

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            metadata = {
                "title": info.get("title", "Unknown Title"),
                "description": info.get("description", ""),
                "channel": info.get("uploader", "Unknown Channel")
            }
            # yt-dlp knows where it saved it
            downloaded_file = ydl.prepare_filename(info)
            base, _ = os.path.splitext(downloaded_file)
            final_file = f"{base}.mp3"
            
            if not os.path.exists(final_file):
                # Fallback check for any .mp3 in that hex prefix
                for f in os.listdir(UPLOAD_DIR):
                    if f.startswith(filename_hex) and f.endswith(".mp3"):
                        final_file = os.path.abspath(os.path.join(UPLOAD_DIR, f))
                        break

            if os.path.exists(final_file):
                return final_file, metadata
                    
            raise Exception("File not found after download completion.")
    except Exception as e:
        print(f"yt-dlp error: {e}")
        # Re-raise so process_media can catch and report it
        raise Exception(f"YouTube Download Error: {str(e)}")

def clean_up_files(*file_paths):
    """Remove temporary files."""
    for path in file_paths:
        if path and os.path.exists(path):
            try:
                os.remove(path)
            except OSError as e:
                print(f"Cleanup error for {path}: {e}")
