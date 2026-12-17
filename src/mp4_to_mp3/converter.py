import shutil
import subprocess
from pathlib import Path


class ConversionError(RuntimeError):
    """Raised when an audio conversion fails."""


def check_dependencies() -> None:
    for executable in ("ffmpeg", "ffprobe"):
        if shutil.which(executable) is None:
            raise ConversionError(f"{executable} was not found in PATH.")


def convert_file(source: Path, destination: Path, bitrate: str = "192k") -> Path:
    """Convert an MP4 file to an audio-only MP3 file."""
    source = Path(source)
    destination = Path(destination)
    if not source.is_file():
        raise FileNotFoundError(f"Input file not found: {source}")
    if source.suffix.lower() != ".mp4":
        raise ValueError("Input file must have an MP4 extension.")
    if destination.suffix.lower() != ".mp3":
        raise ValueError("Output file must have an MP3 extension.")
    if destination.exists():
        raise FileExistsError(f"Output file already exists: {destination}")
    check_dependencies()
    destination.parent.mkdir(parents=True, exist_ok=True)
    command = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-nostdin",
        "-n",
        "-i",
        str(source),
        # Explicit mapping prevents artwork and other streams from being copied.
        "-map",
        "0:a:0",
        "-vn",
        "-sn",
        "-dn",
        "-map_metadata",
        "-1",
        "-map_chapters",
        "-1",
        "-c:a",
        "libmp3lame",
        "-b:a",
        bitrate,
        str(destination),
    ]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise ConversionError(result.stderr.strip() or "FFmpeg conversion failed.")
    return destination
