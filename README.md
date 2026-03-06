<<<<<<< HEAD
# Universal AI Content Summarizer (U-ACS)

U-ACS is a production-ready, full-stack AI web application designed to automatically summarize multiple forms of media, including text, PDF, audio, video, and YouTube URLs.

It uses **OpenAI Whisper** for robust Speech-to-Text conversion and transformer models (**PEGASUS**, **BART**, **T5**) for abstractive text summarization. 

## Features
- **Multi-Modal Input:** Upload `.txt`, `.pdf`, `.mp3`, `.wav`, `.mp4`, or directly paste a YouTube URL.
- **Smart Chunking:** Token-aware semantic chunking with overlap to preserve context across long documents.
- **Timestamped Summaries:** Audio and video transcriptions map summary sections directly to precise timestamps.
- **Automated Fusion:** Short, Medium, and Detailed summary generation using a two-pass chunking and fusion method.
- **Beautiful UI:** Modern, responsive, glassmorphism-inspired web interface.
- **Asynchronous Processing:** Non-blocking backend tasks with real-time progress polling.

## Project Structure
```text
U-ACS/
│
├── app/
│   ├── main.py          # FastAPI application initialization
│   ├── routes.py        # API endpoints and background task logic
│   ├── summarizer.py    # Transformer model inference
│   ├── asr.py           # Whisper ASR integration
│   ├── chunking.py      # Semantic chunk logic
│   ├── fusion.py        # Summary fusion and redundancy removal
│   ├── preprocessing.py # Audio extraction (FFmpeg)
│   ├── utils.py         # File handling and yt-dlp magic
│
├── static/
│   ├── style.css        # Vanilla CSS UI styles
│   ├── script.js        # Drag-and-drop & async fetching
│
├── templates/
│   └── index.html       # HTML UI
│
├── tests/               # Unit testing framework
├── models/              # Local model cache directory
├── uploads/             # Temporary processing directory
├── requirements.txt     # Python dependencies
├── Dockerfile           # Deployment container config
└── README.md            # Documentation
```

## Setup Instructions

### Prerequisites
Before running U-ACS, ensure you have the following installed on your system:
- **Python 3.10+**
- **FFmpeg** (Required for audio extraction and yt-dlp)

### Installation
1. Navigate to the project directory:
   ```bash
   cd U-ACS
   ```
2. Create a virtual environment and activate it:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Running Locally
To start the FastAPI development server:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
Open your browser and navigate to `http://localhost:8000`.

### Docker Deployment
Build the Docker container:
```bash
docker build -t u-acs .
```
Run the container:
```bash
docker run -p 8000:8000 u-acs
```

## Architecture Flow Diagram
```mermaid
graph TD
    A[User UI Input] --> B{Input Type}
    B -->|Text/PDF| C[Text Preprocessor]
    B -->|Audio/Video| D[FFmpeg Extraction & Downsampling]
    B -->|YouTube URL| E[yt-dlp Download]
    E --> D
    
    D --> F[Whisper ASR Model]
    F -->|Raw Transcript & Timestamps| G[Transcript Cleaner]
    
    C --> H[Tokenizer-based Chunking]
    G --> H
    
    H --> I[Transformer Summarizer PEGASUS]
    I -->|Chunk Summaries| J[Fusion Module]
    
    J --> K[Redundancy Removal]
    K --> L[Generate Short/Medium/Detailed]
    
    L --> M[Frontend UI Display]
```

## Evaluation Module (Optional)
The system dependencies include ROUGE and BERTScore for NLP evaluations. You can optionally create an evaluation script `app/evaluation.py` to compare generated summaries against ground truth using these metrics.
=======
# Universal AI Content Summarizer (U-ACS)

U-ACS is a production-ready, full-stack AI web application designed to automatically summarize multiple forms of media, including text, PDF, audio, video, and YouTube URLs.

It uses **OpenAI Whisper** for robust Speech-to-Text conversion and transformer models (**PEGASUS**, **BART**, **T5**) for abstractive text summarization. 

## Features
- **Multi-Modal Input:** Upload `.txt`, `.pdf`, `.mp3`, `.wav`, `.mp4`, or directly paste a YouTube URL.
- **Smart Chunking:** Token-aware semantic chunking with overlap to preserve context across long documents.
- **Timestamped Summaries:** Audio and video transcriptions map summary sections directly to precise timestamps.
- **Automated Fusion:** Short, Medium, and Detailed summary generation using a two-pass chunking and fusion method.
- **Beautiful UI:** Modern, responsive, glassmorphism-inspired web interface.
- **Asynchronous Processing:** Non-blocking backend tasks with real-time progress polling.

## Project Structure
```text
U-ACS/
│
├── app/
│   ├── main.py          # FastAPI application initialization
│   ├── routes.py        # API endpoints and background task logic
│   ├── summarizer.py    # Transformer model inference
│   ├── asr.py           # Whisper ASR integration
│   ├── chunking.py      # Semantic chunk logic
│   ├── fusion.py        # Summary fusion and redundancy removal
│   ├── preprocessing.py # Audio extraction (FFmpeg)
│   ├── utils.py         # File handling and yt-dlp magic
│
├── static/
│   ├── style.css        # Vanilla CSS UI styles
│   ├── script.js        # Drag-and-drop & async fetching
│
├── templates/
│   └── index.html       # HTML UI
│
├── tests/               # Unit testing framework
├── models/              # Local model cache directory
├── uploads/             # Temporary processing directory
├── requirements.txt     # Python dependencies
├── Dockerfile           # Deployment container config
└── README.md            # Documentation
```

## Setup Instructions

### Prerequisites
Before running U-ACS, ensure you have the following installed on your system:
- **Python 3.10+**
- **FFmpeg** (Required for audio extraction and yt-dlp)

### Installation
1. Navigate to the project directory:
   ```bash
   cd U-ACS
   ```
2. Create a virtual environment and activate it:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Running Locally
To start the FastAPI development server:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
Open your browser and navigate to `http://localhost:8000`.

### Docker Deployment
Build the Docker container:
```bash
docker build -t u-acs .
```
Run the container:
```bash
docker run -p 8000:8000 u-acs
```

## Architecture Flow Diagram
```mermaid
graph TD
    A[User UI Input] --> B{Input Type}
    B -->|Text/PDF| C[Text Preprocessor]
    B -->|Audio/Video| D[FFmpeg Extraction & Downsampling]
    B -->|YouTube URL| E[yt-dlp Download]
    E --> D
    
    D --> F[Whisper ASR Model]
    F -->|Raw Transcript & Timestamps| G[Transcript Cleaner]
    
    C --> H[Tokenizer-based Chunking]
    G --> H
    
    H --> I[Transformer Summarizer PEGASUS]
    I -->|Chunk Summaries| J[Fusion Module]
    
    J --> K[Redundancy Removal]
    K --> L[Generate Short/Medium/Detailed]
    
    L --> M[Frontend UI Display]
```

## Evaluation Module (Optional)
The system dependencies include ROUGE and BERTScore for NLP evaluations. You can optionally create an evaluation script `app/evaluation.py` to compare generated summaries against ground truth using these metrics.
>>>>>>> 4cfa0a927d6b6ce09e4f70003a3f6392e0d83f9b
