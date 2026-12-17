from pathlib import Path
from unittest.mock import ANY, patch

from mp4_to_mp3.cli import main
from mp4_to_mp3.converter import ConversionError


def test_batch_continues_after_failure(tmp_path: Path) -> None:
    for name in ("a.mp4", "b.MP4", "ignore.txt"):
        (tmp_path / name).touch()
    with (
        patch("mp4_to_mp3.cli.check_dependencies"),
        patch("mp4_to_mp3.cli.probe_duration", return_value=10.0),
        patch("mp4_to_mp3.cli.convert_file", side_effect=[ConversionError("bad"), None]) as run,
    ):
        assert main([str(tmp_path)]) == 1
        assert run.call_count == 2
        assert run.call_args.args[1] == tmp_path / "b.mp3"


def test_single_output_directory(tmp_path: Path) -> None:
    source = tmp_path / "video.mp4"
    source.touch()
    output = tmp_path / "music"
    with (
        patch("mp4_to_mp3.cli.check_dependencies"),
        patch("mp4_to_mp3.cli.probe_duration", return_value=10.0),
        patch("mp4_to_mp3.cli.convert_file") as run,
    ):
        assert main([str(source), "--output", str(output), "--bitrate", "320k"]) == 0
        run.assert_called_once_with(source, output / "video.mp3", "320k", on_progress=ANY)


def test_empty_directory(tmp_path: Path) -> None:
    assert main([str(tmp_path)]) == 1
