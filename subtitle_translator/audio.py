from __future__ import annotations

import subprocess
from pathlib import Path


def extract_audio_from_video(
    video_path: str | Path,
    output_audio_path: str | Path | None = None,
    overwrite: bool = False,
    audio_codec: str = "wav",
) -> Path:
    """Extract the audio track from a video file using ffmpeg."""
    source = Path(video_path).expanduser().resolve()
    if not source.exists():
        raise FileNotFoundError(f"Video file not found: {source}")

    if output_audio_path is None:
        destination = source.with_suffix(f".{audio_codec}")
    else:
        destination = Path(output_audio_path).expanduser().resolve()

    if destination.resolve() == source.resolve():
        if source.suffix.lower() == ".wav":
            return source.resolve()
        raise RuntimeError(
            "Audio output path cannot equal the input path. Use a different .wav path."
        )

    if destination.exists() and not overwrite:
        raise FileExistsError(f"Output file already exists: {destination}.")

    destination.parent.mkdir(parents=True, exist_ok=True)

    encoder = audio_codec
    if audio_codec.lower() == "wav":
        encoder = "pcm_s16le"

    command = [
        "ffmpeg",
        "-i",
        str(source),
        "-vn",
        "-acodec",
        encoder,
        "-y" if overwrite else "-n",
        str(destination),
    ]

    completed = subprocess.run(command, capture_output=True, text=True, check=False)
    if completed.returncode != 0:
        stderr = completed.stderr.strip() or "Unknown ffmpeg error"
        raise RuntimeError(f"Audio extraction failed: {stderr}")

    return destination
