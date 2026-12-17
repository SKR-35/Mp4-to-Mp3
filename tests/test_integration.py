import json
import shutil
import subprocess
from pathlib import Path

import pytest

from mp4_to_mp3.cli import main

pytestmark = pytest.mark.skipif(
    not shutil.which("ffmpeg") or not shutil.which("ffprobe"),
    reason="FFmpeg and FFprobe are required for integration tests",
)


def make_video(path: Path, *, audio: bool = True) -> None:
    command = [
        "ffmpeg",
        "-v",
        "error",
        "-f",
        "lavfi",
        "-i",
        "color=size=64x64:rate=10",
    ]
    if audio:
        command += ["-f", "lavfi", "-i", "sine=frequency=440:sample_rate=44100"]
    command += ["-t", "1", "-c:v", "mpeg4"]
    if audio:
        command += ["-c:a", "aac"]
    subprocess.run([*command, str(path)], check=True, capture_output=True)


def test_batch_audio_only_and_source_preservation(tmp_path: Path) -> None:
    source = tmp_path / "input"
    source.mkdir()
    output = tmp_path / "output"
    originals = {}
    for name in ("one.mp4", "two.mp4"):
        path = source / name
        make_video(path)
        originals[path] = path.read_bytes()

    assert main([str(source), "--output", str(output)]) == 0
    assert len(list(output.glob("*.mp3"))) == 2
    for path, content in originals.items():
        assert path.read_bytes() == content
        result = subprocess.run(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "stream=codec_name,codec_type",
                "-of",
                "json",
                str(output / path.with_suffix(".mp3").name),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        assert json.loads(result.stdout)["streams"] == [
            {"codec_name": "mp3", "codec_type": "audio"}
        ]


def test_batch_continues_after_missing_audio(tmp_path: Path) -> None:
    make_video(tmp_path / "a.mp4", audio=False)
    make_video(tmp_path / "b.mp4")
    assert main([str(tmp_path)]) == 1
    assert not (tmp_path / "a.mp3").exists()
    assert (tmp_path / "b.mp3").is_file()
