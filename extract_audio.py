from __future__ import annotations

import sys
import shutil
import subprocess
from pathlib import Path


def extract_audio_from_video(
	video_path: str | Path,
	output_audio_path: str | Path | None = None,
	*,
	overwrite: bool = False,
	audio_codec: str = "wav",
) -> Path:
	"""Extract the audio track from a video file.

	Args:
		video_path: Path to the source video file.
		output_audio_path: Optional path for the extracted audio file.
			If omitted, the audio file is created next to the video.
		overwrite: Whether to overwrite an existing output file.
		audio_codec: Output audio format handled by ffmpeg, for example
			"mp3", "wav" or "flac".

	Returns:
		Path to the extracted audio file.

	Raises:
		FileNotFoundError: If the input video does not exist.
		FileExistsError: If the output file already exists and overwrite is False.
		RuntimeError: If ffmpeg is not installed or extraction fails.
	"""

	source = Path(video_path).expanduser().resolve()
	if not source.exists():
		raise FileNotFoundError(f"Video file not found: {source}")

	if shutil.which("ffmpeg") is None:
		raise RuntimeError(
			"ffmpeg is not installed or not available in PATH. "
			"Install it before extracting audio."
		)

	if output_audio_path is None:
		destination = source.with_suffix(f".{audio_codec}")
	else:
		destination = Path(output_audio_path).expanduser().resolve()

	if destination.exists() and not overwrite:
		raise FileExistsError(
			f"Output file already exists: {destination}. "
			"Use overwrite=True to replace it."
		)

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

	completed = subprocess.run(
		command,
		capture_output=True,
		text=True,
		check=False,
	)

	if completed.returncode != 0:
		stderr = completed.stderr.strip() or "Unknown ffmpeg error"
		raise RuntimeError(f"Audio extraction failed: {stderr}")

	return destination


def main() -> int:
	sample_video = Path("cyprien.mp4")
	if not sample_video.exists():
		print(f"Place a video file named '{sample_video.name}' next to this script to test it.")
		return 1

	try:
		output_path = extract_audio_from_video(sample_video, overwrite=True)
	except (FileNotFoundError, FileExistsError, RuntimeError) as error:
		print(error)
		return 1

	print(f"Audio extracted to: {output_path}")
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
