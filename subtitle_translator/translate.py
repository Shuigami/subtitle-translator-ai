from __future__ import annotations

from functools import lru_cache
from importlib import import_module

import torch


def _normalize_language_code(language: str) -> str:
    code = language.strip().lower()
    if not code:
        raise ValueError("Language code must not be empty.")
    return code


@lru_cache(maxsize=32)
def _load_marian_model(model_name: str):
    try:
        transformers = import_module("transformers")
    except ModuleNotFoundError as exc:
        raise ModuleNotFoundError(
            "Transformers is not installed. Install with: pip install transformers sentencepiece torch"
        ) from exc

    device = "cuda" if torch.cuda.is_available() else "cpu"

    tokenizer = transformers.MarianTokenizer.from_pretrained(model_name)
    model = transformers.MarianMTModel.from_pretrained(model_name).to(device)
    return tokenizer, model, device


_OPUS_MT_REPO_LANG: dict[str, str] = {
    "ja": "jap",
    "jp": "jap",
}

_OPUS_MT_PAIR_MODEL: dict[tuple[str, str], str] = {
    ("en", "ko"): "Helsinki-NLP/opus-mt-tc-big-en-ko",
}


def _opus_mt_repo_lang(code: str) -> str:
    return _OPUS_MT_REPO_LANG.get(code, code)


def _opus_mt_model_id(source_code: str, target_code: str) -> str:
    src = _opus_mt_repo_lang(source_code)
    tgt = _opus_mt_repo_lang(target_code)
    pair = (src, tgt)
    if pair in _OPUS_MT_PAIR_MODEL:
        return _OPUS_MT_PAIR_MODEL[pair]
    return f"Helsinki-NLP/opus-mt-{src}-{tgt}"


def _try_translate_texts_marian(
    texts: list[str], model_name: str, batch_size: int
) -> list[str] | None:
    try:
        tokenizer, model, device = _load_marian_model(model_name)
    except Exception:
        return None

    translated: list[str] = []
    for index in range(0, len(texts), batch_size):
        batch = texts[index : index + batch_size]
        encoded = tokenizer(
            batch,
            return_tensors="pt",
            padding=True,
            truncation=True,
        ).to(device)

        generated = model.generate(
            **encoded,
            repetition_penalty=2.0,
            no_repeat_ngram_size=5,
        )
        translated.extend(tokenizer.batch_decode(generated, skip_special_tokens=True))

    return translated


def _translate_texts_marian(texts: list[str], model_name: str, batch_size: int) -> list[str]:
    result = _try_translate_texts_marian(texts, model_name, batch_size)
    if result is None:
        return texts
    return result


_PIVOT_LANG = "en"


def _translate_texts_opus_auto_pivot(
    texts: list[str], source_code: str, target_code: str, batch_size: int
) -> list[str]:
    if source_code == target_code:
        return texts

    if source_code == _PIVOT_LANG:
        out = _try_translate_texts_marian(
            texts, _opus_mt_model_id(_PIVOT_LANG, target_code), batch_size
        )
        if out is not None:
            return out
        return texts

    if target_code == _PIVOT_LANG:
        out = _try_translate_texts_marian(
            texts, _opus_mt_model_id(source_code, _PIVOT_LANG), batch_size
        )
        if out is not None:
            return out
        return texts

    direct_id = _opus_mt_model_id(source_code, target_code)
    direct = _try_translate_texts_marian(texts, direct_id, batch_size)
    if direct is not None:
        return direct

    step1 = _try_translate_texts_marian(
        texts, _opus_mt_model_id(source_code, _PIVOT_LANG), batch_size
    )
    if step1 is None:
        return texts

    step2 = _try_translate_texts_marian(
        step1, _opus_mt_model_id(_PIVOT_LANG, target_code), batch_size
    )
    if step2 is None:
        return texts
    return step2


def translate_segments(
    transcription: dict[str, str | list[dict[str, float | str]]],
    target_language: str,
    *,
    batch_size: int = 8,
    model_name: str | None = None,
) -> list[dict[str, float | str]]:
    """Translate Whisper-like subtitle segments using MarianMT (Helsinki-NLP opus-mt models)."""
    if batch_size <= 0:
        raise ValueError("batch_size must be greater than 0.")

    segments_raw = transcription.get("segments") or []

    source_code = _normalize_language_code(str(transcription.get("language") or "en"))
    target_code = _normalize_language_code(target_language)

    if source_code == "auto":
        raise ValueError(
            "MarianMT does not support source_language='auto'. Provide an explicit code like 'fr'."
        )

    cleaned_segments: list[dict[str, float | str]] = []
    texts_to_translate: list[str] = []
    segment_indexes_to_translate: list[int] = []

    for segment in segments_raw:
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

    if model_name:
        translated_texts = _translate_texts_marian(
            texts_to_translate,
            model_name,
            batch_size,
        )
    else:
        translated_texts = _translate_texts_opus_auto_pivot(
            texts_to_translate,
            source_code,
            target_code,
            batch_size,
        )

    translated_segments = [segment.copy() for segment in cleaned_segments]
    for index, translated_text in zip(segment_indexes_to_translate, translated_texts, strict=True):
        translated_segments[index]["original_text"] = translated_segments[index]["text"]
        translated_segments[index]["text"] = str(translated_text)

    return translated_segments
