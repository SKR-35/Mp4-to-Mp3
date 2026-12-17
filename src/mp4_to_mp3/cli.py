import argparse
from pathlib import Path

from rich.console import Console
from rich.markup import escape
from rich.progress import (
    BarColumn,
    Progress,
    TaskProgressColumn,
    TextColumn,
    TimeElapsedColumn,
    TimeRemainingColumn,
)

from mp4_to_mp3.converter import (
    BITRATES,
    ConversionError,
    check_dependencies,
    convert_file,
    probe_duration,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Convert MP4 files to audio-only MP3 files.")
    parser.add_argument("source", type=Path, help="MP4 file or directory (non-recursive)")
    parser.add_argument("--output", type=Path, help="Output directory")
    parser.add_argument("--bitrate", choices=BITRATES, default="192k")
    args = parser.parse_args(argv)
    console = Console()
    try:
        if args.source.is_dir():
            sources = sorted(
                p for p in args.source.iterdir() if p.is_file() and p.suffix.lower() == ".mp4"
            )
        elif args.source.is_file() and args.source.suffix.lower() == ".mp4":
            sources = [args.source]
        else:
            raise ValueError("Input must be an existing MP4 file or directory.")
        if not sources:
            raise ValueError("No MP4 files found.")
        check_dependencies()
    except (OSError, ValueError, ConversionError) as error:
        console.print(f"Error: {error}", markup=False, highlight=False)
        return 1

    completed = 0
    failed = 0
    jobs = []
    for source in sources:
        try:
            jobs.append((source, probe_duration(source)))
        except (OSError, ConversionError) as error:
            failed += 1
            console.print(f"Failed: {source.name}: {error}", markup=False, highlight=False)

    if not jobs:
        console.print(f"Summary: 0 completed, {failed} failed.")
        return 1

    with Progress(
        TextColumn("{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        TimeElapsedColumn(),
        TextColumn("ETA"),
        TimeRemainingColumn(),
        console=console,
    ) as progress:
        overall = progress.add_task("Overall", total=sum(duration for _, duration in jobs))
        settled = 0.0
        for source, duration in jobs:
            destination = (args.output or source.parent) / source.with_suffix(".mp3").name
            task = progress.add_task(escape(source.name), total=duration)

            def report(seconds: float, task=task, duration=duration, settled=settled) -> None:
                current = min(duration, max(0.0, seconds))
                progress.update(task, completed=current)
                progress.update(overall, completed=settled + current)

            try:
                convert_file(source, destination, args.bitrate, on_progress=report)
            except (OSError, ValueError, ConversionError) as error:
                failed += 1
                console.print(f"Failed: {source.name}: {error}", markup=False, highlight=False)
            else:
                completed += 1
                console.print(f"Completed: {destination}", markup=False, highlight=False)
            finally:
                progress.remove_task(task)
            # Overall progress measures resolved work, including failed jobs.
            settled += duration
            progress.update(overall, completed=settled)
    console.print(f"Summary: {completed} completed, {failed} failed.")
    return int(failed > 0)
