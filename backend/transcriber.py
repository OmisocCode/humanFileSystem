from faster_whisper import WhisperModel
import os, uuid

_model = None

def get_model():
    global _model
    if _model is None:
        _model = WhisperModel("small", device="cpu", compute_type="int8")
    return _model

def transcribe(audio_path: str, language: str = "it") -> str:
    model = get_model()
    segments, _ = model.transcribe(audio_path, language=language)
    return " ".join(s.text.strip() for s in segments)
