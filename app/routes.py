import os
import uuid
import asyncer
from fastapi import APIRouter, UploadFile, File, Form, BackgroundTasks, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates

from app.utils import save_uploaded_file, download_youtube_audio, clean_up_files
from app.preprocessing import extract_audio_from_video, preprocess_audio, read_text_file
from app.asr import transcribe_audio, clean_transcript
from app.chunking import chunk_transcript, chunk_text
from app.summarizer import summarize_chunks
from app.fusion import fuse_summaries

router = APIRouter()
templates = Jinja2Templates(directory="templates")

# Simple in-memory job store
jobs = {}

@router.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@router.post("/api/upload")
async def upload_file(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(None),
    youtube_url: str = Form(None)
):
    job_id = str(uuid.uuid4())
    jobs[job_id] = {"status": "pending", "progress": 0, "result": None, "error": None}

    if youtube_url:
        background_tasks.add_task(process_media, job_id, None, youtube_url, "youtube")
    elif file:
        file_ext = file.filename.split(".")[-1].lower()
        # The filename is sanitized inside save_uploaded_file
        file_path = save_uploaded_file(await file.read(), f"{job_id}_{file.filename}")
        
        if file_ext in ["txt", "pdf"]:
            background_tasks.add_task(process_text, job_id, file_path)
        elif file_ext in ["mp4", "avi", "mov", "mkv"]:
            background_tasks.add_task(process_media, job_id, file_path, None, "video")
        elif file_ext in ["mp3", "wav", "m4a", "flac"]:
            background_tasks.add_task(process_media, job_id, file_path, None, "audio")
        else:
            jobs[job_id] = {"status": "error", "error": "Unsupported file format"}
    else:
        jobs[job_id] = {"status": "error", "error": "No input provided"}

    return {"job_id": job_id}

@router.get("/api/status/{job_id}")
async def get_status(job_id: str):
    job = jobs.get(job_id)
    if not job:
        return JSONResponse(status_code=404, content={"error": "Job not found"})
    return job

async def process_media(job_id: str, file_path: str = None, url: str = None, media_type: str = "audio"):
    try:
        jobs[job_id]["status"] = "extracting_audio"
        jobs[job_id]["progress"] = 10
        
        audio_path = None
        temp_files = []
        context = ""

        if media_type == "youtube":
            audio_path, metadata = download_youtube_audio(url)
            if not audio_path:
                raise Exception("Failed to download YouTube audio")
            temp_files.append(audio_path)
            # Add context for summarization
            context = f"Video Title: {metadata['title']}\nDescription: {metadata['description'][:500]}"
        elif media_type == "video":
            audio_path = extract_audio_from_video(file_path)
            temp_files.extend([file_path, audio_path])
            context = f"Video File: {os.path.basename(file_path)}"
        else:
            audio_path = file_path
            temp_files.append(file_path)
            context = f"Audio File: {os.path.basename(file_path)}"

        jobs[job_id]["status"] = "preprocessing_audio"
        jobs[job_id]["progress"] = 20
        processed_audio = preprocess_audio(audio_path)
        if processed_audio != audio_path:
             temp_files.append(processed_audio)

        jobs[job_id]["status"] = "transcribing"
        jobs[job_id]["progress"] = 30
        
        # This will block if not using true async, but background tasks are fine enough
        transcript_data = transcribe_audio(processed_audio)
        segments = clean_transcript(transcript_data["segments"])

        jobs[job_id]["status"] = "chunking"
        jobs[job_id]["progress"] = 60
        chunks = chunk_transcript(segments)

        jobs[job_id]["status"] = "summarizing"
        jobs[job_id]["progress"] = 70
        chunk_summaries = summarize_chunks(chunks, context=context)

        jobs[job_id]["status"] = "fusing"
        jobs[job_id]["progress"] = 90
        final_summary = fuse_summaries(chunk_summaries, context=context)

        jobs[job_id]["progress"] = 100
        jobs[job_id]["status"] = "completed"
        jobs[job_id]["result"] = {
            "transcript": transcript_data["text"],
            "language": transcript_data["language"],
            "chunk_summaries": chunk_summaries,
            "final_summary": final_summary
        }

        clean_up_files(*temp_files)
    except Exception as e:
        jobs[job_id] = {"status": "error", "error": str(e), "progress": 0}


async def process_text(job_id: str, file_path: str):
    try:
        jobs[job_id]["status"] = "reading_text"
        jobs[job_id]["progress"] = 10
        
        text = read_text_file(file_path)
        context = f"Text File: {os.path.basename(file_path)}"

        jobs[job_id]["status"] = "chunking"
        jobs[job_id]["progress"] = 30
        chunks = chunk_text(text)

        jobs[job_id]["status"] = "summarizing"
        jobs[job_id]["progress"] = 50
        chunk_summaries = summarize_chunks(chunks, context=context)

        jobs[job_id]["status"] = "fusing"
        jobs[job_id]["progress"] = 80
        final_summary = fuse_summaries(chunk_summaries, context=context)

        jobs[job_id]["progress"] = 100
        jobs[job_id]["status"] = "completed"
        jobs[job_id]["result"] = {
            "transcript": text,
            "language": "unknown",
            "chunk_summaries": chunk_summaries,
            "final_summary": final_summary
        }

        clean_up_files(file_path)
    except Exception as e:
        jobs[job_id] = {"status": "error", "error": str(e), "progress": 0}
