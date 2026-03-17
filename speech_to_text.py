from pathlib import Path
from importlib import import_module


def transcribe_wav_with_whisper(
	wav_file: str | Path,
	model_size: str = "small",
	language: str | None = None,
) -> list[dict[str, float | str]]:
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
			"Whisper is not installed. Install it with: pip install openai-whisper"
		) from exc

	model = whisper.load_model(model_size)
	result = model.transcribe(str(audio_path), language=language)
	raw_segments = result.get("segments", [])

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
			}
		)

	return segments


if __name__ == "__main__":
	transcription = transcribe_wav_with_whisper("corbeau.wav", model_size="small", language="fr")
	print(transcription)
