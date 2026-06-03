import os

from dotenv import load_dotenv
from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from agents.meeting_analysis_workflow import (
    MeetingAnalysisError,
    analyze_meeting_transcript,
)
from services.audio_storage import InvalidAudioFileError, save_audio_file
from services.transcription_service import (
    AudioFileNotFoundError,
    EmptyTranscriptError,
    TranscriptionAPIError,
    transcribe_audio_file,
)

load_dotenv()

app = FastAPI(title="AI Meeting Copilot API")

frontend_origin = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def read_root() -> dict[str, str]:
    return {"message": "AI Meeting Copilot Backend Running"}


@app.post("/upload-audio")
async def upload_audio(file: UploadFile = File(...)):
    try:
        filename = await save_audio_file(file)
    except InvalidAudioFileError as error:
        return JSONResponse(status_code=400, content={"error": str(error)})

    return {
        "message": "File uploaded successfully",
        "filename": filename,
    }


class TranscriptionRequest(BaseModel):
    filename: str


@app.post("/transcribe")
async def transcribe_audio(request: TranscriptionRequest):
    try:
        transcript = transcribe_audio_file(request.filename)
    except AudioFileNotFoundError as error:
        return JSONResponse(status_code=404, content={"error": str(error)})
    except TranscriptionAPIError as error:
        return JSONResponse(status_code=502, content={"error": str(error)})
    except EmptyTranscriptError as error:
        return JSONResponse(status_code=422, content={"error": str(error)})

    return {"transcript": transcript}


class MeetingAnalysisRequest(BaseModel):
    transcript: str


@app.post("/analyze-meeting")
async def analyze_meeting(request: MeetingAnalysisRequest):
    try:
        return analyze_meeting_transcript(request.transcript)
    except MeetingAnalysisError as error:
        return JSONResponse(status_code=502, content={"error": str(error)})
