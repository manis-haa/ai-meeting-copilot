# OpenAI Whisper Transcription Step

This step adds speech-to-text transcription only. It does not include
LangGraph, summaries, vector storage, RAG, or any other AI workflow.

## Configure The API Key

Open `backend/.env` and replace the placeholder:

```dotenv
FRONTEND_ORIGIN=http://localhost:5173
OPENAI_API_KEY=your_key_here
```

Keep this key private. The backend `.gitignore` already excludes `.env`.

## Install The New Dependency

```powershell
cd "$env:USERPROFILE\OneDrive\Desktop\ai-meeting-copilot\backend"
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Restart the backend server after changing the API key:

```powershell
python -m uvicorn app:app --reload --port 8000
```

## What Changed

- `backend/services/transcription_service.py`: sends stored audio to the
  OpenAI Audio API using `whisper-1` and validates the result.
- `backend/app.py`: adds `POST /transcribe` with a JSON filename body.
- `backend/.env`: adds the server-side `OPENAI_API_KEY` placeholder.
- `backend/requirements.txt`: adds the OpenAI Python SDK.
- `frontend/src/components/TranscriptionCard.jsx`: adds the transcription
  request, loading state, result card, and error state.
- `frontend/src/components/AudioUpload.jsx`: displays transcription controls
  after a successful upload.

## Complete Changed Source Files

### `backend/app.py`

```python
import os

from dotenv import load_dotenv
from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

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
```

### `backend/services/transcription_service.py`

```python
import os
from pathlib import Path

from openai import OpenAI, OpenAIError

UPLOAD_DIRECTORY = Path(__file__).resolve().parent.parent / "uploads"
TRANSCRIPTION_MODEL = "whisper-1"


class AudioFileNotFoundError(FileNotFoundError):
    pass


class TranscriptionAPIError(RuntimeError):
    pass


class EmptyTranscriptError(ValueError):
    pass


def transcribe_audio_file(filename: str) -> str:
    safe_filename = Path(filename).name
    audio_path = UPLOAD_DIRECTORY / safe_filename

    if not safe_filename or not audio_path.is_file():
        raise AudioFileNotFoundError("Uploaded audio file not found")

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key == "your_key_here":
        raise TranscriptionAPIError("OpenAI API key is not configured")

    try:
        client = OpenAI(api_key=api_key)
        with audio_path.open("rb") as audio_file:
            transcription = client.audio.transcriptions.create(
                model=TRANSCRIPTION_MODEL,
                file=audio_file,
            )
    except OpenAIError as error:
        raise TranscriptionAPIError("Unable to transcribe audio with OpenAI") from error

    transcript = (transcription.text or "").strip()
    if not transcript:
        raise EmptyTranscriptError("OpenAI returned an empty transcript")

    return transcript
```

### `backend/requirements.txt`

```text
fastapi
uvicorn[standard]
python-dotenv
python-multipart
openai
```

### `backend/.env`

```dotenv
FRONTEND_ORIGIN=http://localhost:5173
OPENAI_API_KEY=your_key_here
```

### `frontend/src/components/AudioUpload.jsx`

```jsx
import { useState } from "react";
import axios from "axios";
import TranscriptionCard from "./TranscriptionCard.jsx";

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

function AudioUpload() {
  const [selectedFile, setSelectedFile] = useState(null);
  const [status, setStatus] = useState("idle");
  const [message, setMessage] = useState("");
  const [uploadedFilename, setUploadedFilename] = useState("");

  const handleFileChange = (event) => {
    setSelectedFile(event.target.files[0] ?? null);
    setStatus("idle");
    setMessage("");
    setUploadedFilename("");
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      setStatus("error");
      setMessage("Please select an mp3 or wav file.");
      return;
    }

    const formData = new FormData();
    formData.append("file", selectedFile);

    setStatus("uploading");
    setMessage("");
    setUploadedFilename("");

    try {
      const response = await axios.post(`${API_URL}/upload-audio`, formData);
      setStatus("success");
      setMessage(response.data.message);
      setUploadedFilename(response.data.filename);
    } catch (error) {
      setStatus("error");
      setMessage(
        error.response?.data?.error ??
          error.response?.data?.detail ??
          "Unable to upload the file. Please try again.",
      );
    }
  };

  return (
    <div className="mt-8 rounded-2xl border border-slate-700 bg-slate-950/70 p-5">
      <h2 className="text-xl font-semibold">Upload Meeting Audio</h2>
      <p className="mt-2 text-sm text-slate-400">Supported formats: mp3, wav</p>

      <input
        className="mt-5 block w-full rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm file:mr-4 file:rounded-md file:border-0 file:bg-cyan-400 file:px-3 file:py-2 file:font-semibold file:text-slate-950 hover:file:bg-cyan-300"
        type="file"
        accept=".mp3,.wav,audio/mpeg,audio/wav"
        onChange={handleFileChange}
      />

      <button
        className="mt-4 rounded-lg bg-cyan-400 px-4 py-2 font-semibold text-slate-950 transition hover:bg-cyan-300 disabled:cursor-not-allowed disabled:opacity-60"
        type="button"
        disabled={status === "uploading"}
        onClick={handleUpload}
      >
        {status === "uploading" ? "Uploading..." : "Upload"}
      </button>

      {status === "success" && (
        <>
          <p className="mt-4 text-sm text-emerald-300">
            {message} Uploaded filename: {uploadedFilename}
          </p>
          <TranscriptionCard filename={uploadedFilename} />
        </>
      )}

      {status === "error" && (
        <p className="mt-4 text-sm text-red-300">{message}</p>
      )}
    </div>
  );
}

export default AudioUpload;
```

### `frontend/src/components/TranscriptionCard.jsx`

```jsx
import { useState } from "react";
import axios from "axios";

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

function TranscriptionCard({ filename }) {
  const [status, setStatus] = useState("idle");
  const [transcript, setTranscript] = useState("");
  const [errorMessage, setErrorMessage] = useState("");

  const handleTranscription = async () => {
    setStatus("loading");
    setTranscript("");
    setErrorMessage("");

    try {
      const response = await axios.post(`${API_URL}/transcribe`, { filename });
      setTranscript(response.data.transcript);
      setStatus("success");
    } catch (error) {
      setErrorMessage(
        error.response?.data?.error ??
          "Unable to transcribe the audio. Please try again.",
      );
      setStatus("error");
    }
  };

  return (
    <div className="mt-5 border-t border-slate-700 pt-5">
      <button
        className="rounded-lg bg-indigo-400 px-4 py-2 font-semibold text-slate-950 transition hover:bg-indigo-300 disabled:cursor-not-allowed disabled:opacity-60"
        type="button"
        disabled={status === "loading"}
        onClick={handleTranscription}
      >
        {status === "loading" ? "Transcribing..." : "Transcribe Audio"}
      </button>

      {status === "error" && (
        <p className="mt-4 text-sm text-red-300">{errorMessage}</p>
      )}

      {status === "success" && (
        <div className="mt-5 rounded-xl border border-slate-700 bg-slate-900 p-4">
          <h3 className="font-semibold text-indigo-300">Transcript</h3>
          <p className="mt-3 whitespace-pre-wrap text-sm leading-6 text-slate-200">
            {transcript}
          </p>
        </div>
      )}
    </div>
  );
}

export default TranscriptionCard;
```
