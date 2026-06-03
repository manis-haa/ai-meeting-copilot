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
