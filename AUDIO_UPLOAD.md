# Audio Upload Step

This step adds audio upload only. It does not include Whisper, LangGraph,
vector storage, RAG, or any AI functionality.

## What Changed

- `backend/app.py`: adds `POST /upload-audio`.
- `backend/services/audio_storage.py`: validates `.mp3` and `.wav` filenames
  and saves accepted files in `backend/uploads/`.
- `backend/requirements.txt`: adds `python-multipart`, which FastAPI uses to
  receive uploaded form files.
- `frontend/src/components/AudioUpload.jsx`: adds the file picker, upload
  button, Axios request, and user-facing states.
- `frontend/src/App.jsx`: renders the audio upload component.
- `frontend/package.json`: adds Axios.
- `frontend/package-lock.json`: updated automatically by `npm install`.

## Install New Dependencies

Backend:

```powershell
cd "$env:USERPROFILE\OneDrive\Desktop\ai-meeting-copilot\backend"
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Frontend:

```powershell
cd "$env:USERPROFILE\OneDrive\Desktop\ai-meeting-copilot\frontend"
npm.cmd install
```

Restart the backend and frontend development servers if they are not already
running.

## Complete Changed Source Files

### `backend/app.py`

```python
import os

from dotenv import load_dotenv
from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from services.audio_storage import InvalidAudioFileError, save_audio_file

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
```

### `backend/services/audio_storage.py`

```python
from pathlib import Path
from shutil import copyfileobj

from fastapi import UploadFile

ALLOWED_AUDIO_EXTENSIONS = {".mp3", ".wav"}
UPLOAD_DIRECTORY = Path(__file__).resolve().parent.parent / "uploads"
INVALID_AUDIO_ERROR = "Only mp3 and wav files are allowed"


class InvalidAudioFileError(ValueError):
    pass


async def save_audio_file(file: UploadFile) -> str:
    original_filename = Path(file.filename or "").name
    extension = Path(original_filename).suffix.lower()

    if not original_filename or extension not in ALLOWED_AUDIO_EXTENSIONS:
        raise InvalidAudioFileError(INVALID_AUDIO_ERROR)

    UPLOAD_DIRECTORY.mkdir(parents=True, exist_ok=True)
    destination = UPLOAD_DIRECTORY / original_filename

    try:
        with destination.open("wb") as uploaded_file:
            copyfileobj(file.file, uploaded_file)
    finally:
        await file.close()

    return original_filename
```

### `backend/requirements.txt`

```text
fastapi
uvicorn[standard]
python-dotenv
python-multipart
```

### `frontend/src/components/AudioUpload.jsx`

```jsx
import { useState } from "react";
import axios from "axios";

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
        <p className="mt-4 text-sm text-emerald-300">
          {message} Uploaded filename: {uploadedFilename}
        </p>
      )}

      {status === "error" && (
        <p className="mt-4 text-sm text-red-300">{message}</p>
      )}
    </div>
  );
}

export default AudioUpload;
```

### `frontend/src/App.jsx`

```jsx
import { useEffect, useState } from "react";
import AudioUpload from "./components/AudioUpload.jsx";

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

function App() {
  const [backendStatus, setBackendStatus] = useState("Checking...");

  useEffect(() => {
    const checkBackend = async () => {
      try {
        const response = await fetch(API_URL);

        if (!response.ok) {
          throw new Error("Backend request failed");
        }

        const data = await response.json();
        setBackendStatus(
          data.message === "AI Meeting Copilot Backend Running"
            ? "Connected"
            : "Unexpected response",
        );
      } catch {
        setBackendStatus("Disconnected");
      }
    };

    checkBackend();
  }, []);

  return (
    <main className="flex min-h-screen items-center justify-center bg-slate-950 px-6 text-slate-100">
      <section className="w-full max-w-xl rounded-3xl border border-slate-800 bg-slate-900 p-10 shadow-2xl">
        <p className="text-sm font-semibold uppercase tracking-[0.25em] text-cyan-400">
          Project Setup
        </p>
        <h1 className="mt-4 text-4xl font-bold tracking-tight">
          AI Meeting Copilot
        </h1>
        <div className="mt-8 rounded-2xl border border-slate-700 bg-slate-950/70 p-5">
          <p className="text-lg">
            Backend Status:{" "}
            <span className="font-semibold text-cyan-300">{backendStatus}</span>
          </p>
        </div>
        <AudioUpload />
      </section>
    </main>
  );
}

export default App;
```

### `frontend/package.json`

```json
{
  "name": "ai-meeting-copilot-frontend",
  "private": true,
  "version": "0.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "@vitejs/plugin-react": "^4.4.1",
    "@tailwindcss/vite": "^4.1.7",
    "axios": "^1.9.0",
    "tailwindcss": "^4.1.7",
    "vite": "^6.3.5",
    "react": "^19.1.0",
    "react-dom": "^19.1.0"
  },
  "devDependencies": {}
}
```
