import os
from pathlib import Path
from shutil import copy2

import imageio_ffmpeg
import whisper

UPLOAD_DIRECTORY = Path(__file__).resolve().parent.parent / "uploads"
LOCAL_FFMPEG_DIRECTORY = Path(__file__).resolve().parent.parent / ".ffmpeg"
TRANSCRIPTION_MODEL = os.getenv("WHISPER_MODEL", "tiny")
_whisper_model = None


class AudioFileNotFoundError(FileNotFoundError):
    pass


class TranscriptionAPIError(RuntimeError):
    pass


class EmptyTranscriptError(ValueError):
    pass


def get_whisper_model():
    global _whisper_model

    if _whisper_model is None:
        _whisper_model = whisper.load_model(TRANSCRIPTION_MODEL)

    return _whisper_model


def configure_ffmpeg() -> None:
    bundled_ffmpeg = Path(imageio_ffmpeg.get_ffmpeg_exe())
    local_ffmpeg = LOCAL_FFMPEG_DIRECTORY / "ffmpeg.exe"

    LOCAL_FFMPEG_DIRECTORY.mkdir(parents=True, exist_ok=True)
    if not local_ffmpeg.exists():
        copy2(bundled_ffmpeg, local_ffmpeg)

    os.environ["PATH"] = f"{LOCAL_FFMPEG_DIRECTORY}{os.pathsep}{os.environ['PATH']}"


def transcribe_audio_file(filename: str) -> str:
    safe_filename = Path(filename).name
    audio_path = UPLOAD_DIRECTORY / safe_filename

    if not safe_filename or not audio_path.is_file():
        raise AudioFileNotFoundError("Uploaded audio file not found")

    try:
        configure_ffmpeg()
        model = get_whisper_model()
        transcription = model.transcribe(str(audio_path), fp16=False)
    except Exception as error:
        raise TranscriptionAPIError(
            "Local Whisper transcription failed. Check that FFmpeg is installed and the audio file is valid."
        ) from error

    transcript = (transcription.get("text") or "").strip()
    if not transcript:
        raise EmptyTranscriptError("Local Whisper returned an empty transcript")

    return transcript
