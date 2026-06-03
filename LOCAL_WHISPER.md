# Local Whisper Transcription

The project now uses local Whisper instead of the paid OpenAI API for
speech-to-text. Upload and frontend behavior stay the same.

## What Changed

- `backend/services/transcription_service.py` now loads Whisper locally.
- `backend/requirements.txt` uses `openai-whisper` and `imageio-ffmpeg`.
- `backend/.env` now uses `WHISPER_MODEL=tiny`.
- `backend/.gitignore` ignores the generated `.ffmpeg/` helper directory.

## Model Choice

The default is:

```dotenv
WHISPER_MODEL=tiny
```

Use `tiny` for the fastest demo. Change it to `base` if you want better
accuracy and can accept slower transcription:

```dotenv
WHISPER_MODEL=base
```

Restart the backend after changing the model.

## Run Commands

Backend:

```powershell
cd "$env:USERPROFILE\OneDrive\Desktop\ai-meeting-copilot\backend"
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app:app --reload --port 8000
```

Frontend:

```powershell
cd "$env:USERPROFILE\OneDrive\Desktop\ai-meeting-copilot\frontend"
npm.cmd run dev
```

## Notes

The first transcription may take longer because Whisper downloads the selected
model. After that, it reuses the downloaded model. Short demo audio clips are
recommended for a smooth laptop demo.
