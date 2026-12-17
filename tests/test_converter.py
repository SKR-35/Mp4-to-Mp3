from pathlib import Path

import pytest

from mp4_to_mp3.converter import convert_file


def test_missing_input_file(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        convert_file(tmp_path / "missing.mp4", tmp_path / "output.mp3")


def test_invalid_input_extension(tmp_path: Path) -> None:
    source = tmp_path / "video.avi"
    source.touch()
    with pytest.raises(ValueError):
        convert_file(source, tmp_path / "output.mp3")


def test_invalid_output_extension(tmp_path: Path) -> None:
    source = tmp_path / "video.mp4"
    source.touch()
    with pytest.raises(ValueError):
        convert_file(source, tmp_path / "output.wav")


def test_existing_output_is_protected(tmp_path: Path) -> None:
    source = tmp_path / "video.mp4"
    source.touch()
    destination = tmp_path / "output.mp3"
    destination.write_bytes(b"existing content")
    with pytest.raises(FileExistsError):
        convert_file(source, destination)
    assert destination.read_bytes() == b"existing content"


def test_failed_conversion_cleans_partial_output(tmp_path: Path, monkeypatch) -> None:
    from subprocess import CompletedProcess

    from mp4_to_mp3 import converter

    source = tmp_path / "video.mp4"
    source.touch()
    destination = tmp_path / "video.mp3"

    def fail(command, **kwargs):
        Path(command[-1]).write_bytes(b"partial")
        return CompletedProcess(command, 1, stderr="failed")

    monkeypatch.setattr(converter, "check_dependencies", lambda: None)
    monkeypatch.setattr(converter.subprocess, "run", fail)
    with pytest.raises(converter.ConversionError):
        converter.convert_file(source, destination)
    assert list(tmp_path.iterdir()) == [source]


def test_real_conversion_progress(tmp_path: Path) -> None:
    import shutil
    import subprocess

    from mp4_to_mp3.converter import probe_duration

    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        pytest.skip("FFmpeg and FFprobe required")
    source = tmp_path / "sample.mp4"
    destination = tmp_path / "sample.mp3"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=duration=2", str(source)],
        check=True,
    )
    assert probe_duration(source) == pytest.approx(2, abs=0.1)
    updates = []
    convert_file(source, destination, on_progress=updates.append)
    assert updates and max(updates) >= 1.9
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "stream=codec_type",
            "-of",
            "csv=p=0",
            str(destination),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    assert result.stdout.strip() == "audio"
