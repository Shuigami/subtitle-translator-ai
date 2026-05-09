from pathlib import Path
from importlib import import_module


def _detect_language_with_whisper(model, whisper_module, audio_path: Path) -> str:
    audio = whisper_module.load_audio(str(audio_path))
    audio = whisper_module.pad_or_trim(audio)
    mel = whisper_module.log_mel_spectrogram(audio).to(model.device)
    _, probabilities = model.detect_language(mel)
    return str(max(probabilities, key=probabilities.get))


def transcribe_wav_with_whisper(
    wav_file: str | Path,
    model_size: str = "small",
    language: str | None = None,
    *,
    auto_detect_language: bool = True,
) -> dict[str, str | list[dict[str, float | str]]]:
    """Transcribe a .wav file and return structured Whisper segments."""
    audio_path = Path(wav_file)

    if not audio_path.exists():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")
    if audio_path.suffix.lower() != ".wav":
        raise ValueError("The input file must have a .wav extension.")

    try:
        whisper = import_module("whisper")
    except ModuleNotFoundError as exc:
        raise ModuleNotFoundError(
            "Whisper is not installed. Install the project dependencies (e.g. openai-whisper)."
        ) from exc

    model = whisper.load_model(model_size)
    resolved_language = language

    if resolved_language is None and auto_detect_language:
        resolved_language = _detect_language_with_whisper(model, whisper, audio_path)

    result = model.transcribe(str(audio_path), language=resolved_language)
    raw_segments = result.get("segments", [])
    detected_language = str(result.get("language") or resolved_language or "unknown")

    segments: list[dict[str, float | str]] = []
    for segment in raw_segments:
        text = str(segment.get("text", "")).strip()
        if not text:
            continue
        segments.append(
            {
                "start": round(float(segment.get("start", 0.0)), 1),
                "end": round(float(segment.get("end", 0.0)), 1),
                "text": text,
                "original_text": text,
            }
        )

    return {
        "language": detected_language,
        "segments": segments,
    }
