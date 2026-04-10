from extract_audio import extract_audio_from_video
from speech_to_text import transcribe_wav_with_whisper
from translate import translate_segments


def process_video(video_path: str, target_language: str = "en"):

    print("Step 1: Extracting audio...")
    audio_path = extract_audio_from_video(video_path, overwrite=True)

    print("Step 2: Transcribing...")
    # segments = transcribe_wav_with_whisper(audio_path)
    result = transcribe_wav_with_whisper(audio_path)
    segments = result["segments"]
    detected_language = result["language"]

    print("Step 3: Translating...")
    # translated_segments = translate_segments(
    #     segments,
    #     target_language=target_language,
    #     source_language="fr"
    # )
    translated_segments = translate_segments(
        segments,
        target_language=target_language,
        source_language=detected_language
    )

    print("Pipeline finished")

    return {
        "segments": translated_segments
    }