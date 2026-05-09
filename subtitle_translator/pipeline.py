import os

from subtitle_translator.audio import extract_audio_from_video
from subtitle_translator.paths import OUTPUT_DIR
from subtitle_translator.speech import transcribe_wav_with_whisper
from subtitle_translator.srt_utils import generate_srt
from subtitle_translator.translate import translate_segments


def process_video(video_path: str, target_language: str = "en") -> dict:
    """Run extraction → Whisper transcription → MarianMT translation → SRT file."""
    audio_path = extract_audio_from_video(video_path, overwrite=True)

    result = transcribe_wav_with_whisper(audio_path)
    segments = result["segments"]
    detected_language = result["language"]

    translated_segments = translate_segments(result, target_language=target_language)

    base_name = os.path.splitext(os.path.basename(video_path))[0]
    srt_path = OUTPUT_DIR / f"{base_name}_{target_language}.srt"
    generate_srt(translated_segments, srt_path)

    return {
        "segments": translated_segments,
        "srt_path": str(srt_path),
        "language": detected_language,
    }
