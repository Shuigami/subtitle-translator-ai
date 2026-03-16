from __future__ import annotations

from collections.abc import Iterable
from importlib import import_module
from functools import lru_cache


def _normalize_language_code(language: str) -> str:
	code = language.strip().lower()
	if not code:
		raise ValueError("Language code must not be empty.")
	return code


@lru_cache(maxsize=32)
def _load_marian_model(model_name: str):
	"""Load and cache Marian tokenizer/model to avoid re-downloading each call."""
	try:
		transformers = import_module("transformers")
	except ModuleNotFoundError as exc:
		raise ModuleNotFoundError(
			"Transformers is not installed. Install with: pip install transformers sentencepiece torch"
		) from exc

	tokenizer = transformers.MarianTokenizer.from_pretrained(model_name)
	model = transformers.MarianMTModel.from_pretrained(model_name)
	return tokenizer, model


def _translate_texts_marian(texts: list[str], model_name: str, batch_size: int) -> list[str]:
	tokenizer, model = _load_marian_model(model_name)
	translated: list[str] = []

	for index in range(0, len(texts), batch_size):
		batch = texts[index : index + batch_size]
		encoded = tokenizer(
			batch,
			return_tensors="pt",
			padding=True,
			truncation=True,
		)
		generated = model.generate(**encoded)
		translated.extend(tokenizer.batch_decode(generated, skip_special_tokens=True))

	return translated


def translate_segments(
	segments: Iterable[dict[str, float | str]],
	target_language: str,
	*,
	source_language: str = "fr",
	batch_size: int = 8,
	model_name: str | None = None,
) -> list[dict[str, float | str]]:
	"""Translate Whisper-like subtitle segments using MarianMT.

	Expected input segment format:
		{"start": 0.0, "end": 1.2, "text": "Bonjour"}

	Args:
		segments: Iterable of subtitle segments.
		target_language: Destination language code (for example "en", "fr", "es").
		source_language: Source language code (for example "fr").
		batch_size: Number of subtitle lines translated at once.
		model_name: Optional custom Marian model name.
			Defaults to: Helsinki-NLP/opus-mt-<source>-<target>

	Returns:
		A new list of segments with translated "text" while preserving
		"start" and "end" values.

	Raises:
		ModuleNotFoundError: If Transformers dependencies are not installed.
		ValueError: If language or batch arguments are invalid.
	"""

	if batch_size <= 0:
		raise ValueError("batch_size must be greater than 0.")

	source_code = _normalize_language_code(source_language)
	target_code = _normalize_language_code(target_language)

	if source_code == "auto":
		raise ValueError(
			"MarianMT does not support source_language='auto'. Provide an explicit code like 'fr'."
		)

	selected_model = model_name or f"Helsinki-NLP/opus-mt-{source_code}-{target_code}"

	cleaned_segments: list[dict[str, float | str]] = []
	texts_to_translate: list[str] = []
	segment_indexes_to_translate: list[int] = []

	for segment in segments:
		text = str(segment.get("text", "")).strip()

		cleaned_segment = {
			"start": float(segment.get("start", 0.0)),
			"end": float(segment.get("end", 0.0)),
			"text": text,
		}
		cleaned_segments.append(cleaned_segment)

		if text:
			segment_indexes_to_translate.append(len(cleaned_segments) - 1)
			texts_to_translate.append(text)

	if not texts_to_translate:
		return cleaned_segments

	translated_texts = _translate_texts_marian(
		texts_to_translate,
		model_name=selected_model,
		batch_size=batch_size,
	)

	translated_segments = [segment.copy() for segment in cleaned_segments]
	for index, translated_text in zip(segment_indexes_to_translate, translated_texts, strict=True):
		translated_segments[index]["text"] = str(translated_text)

	return translated_segments


if __name__ == "__main__":
	sample_segments = [
		{"start": 0.0, "end": 2.0, "text": "Le Corbeau et le Renard"},
		{"start": 2.0, "end": 4.0, "text": "Bonjour Monsieur du Corbeau."},
	]

	print(
		translate_segments(
			sample_segments,
			source_language="fr",
			target_language="en",
		)
	)
