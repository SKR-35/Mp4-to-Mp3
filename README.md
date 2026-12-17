![Python](https://img.shields.io/badge/Python-3.13%2B-3776AB?logo=python&logoColor=white)
![Engine](https://img.shields.io/badge/Engine-FFmpeg-007808?logo=ffmpeg&logoColor=white)
![uv](https://img.shields.io/badge/Package%20manager-uv-6E56CF)
[![CI](https://img.shields.io/github/actions/workflow/status/SKR-35/Mp4-to-Mp3/ci.yml?branch=master&label=CI&logo=githubactions&logoColor=white)](https://github.com/SKR-35/Mp4-to-Mp3/actions/workflows/ci.yml)

# MP4 to MP3

**Convert MP4 files into audio-only MP3 files with a lightweight Python CLI.**

Process individual files or entire directories locally using FFmpeg, with live progress, estimated remaining time and a final conversion summary.

## Features

| Capability | Description |
| --- | --- |
| Single-file conversion | Convert an MP4 file into MP3 |
| Batch processing | Process MP4 files in a directory sequentially |
| Audio-only output | Select the first audio stream; exclude video, artwork and source metadata |
| Audio quality | Configurable bitrate; 192 kbps by default, 44.1 kHz sample rate |
| Live progress | Per-file and duration-weighted overall progress with ETA |
| Safe output | Preserve source files and refuse to overwrite existing outputs |
| Error handling | Continue after individual failures and report final counts |

## Architecture

```mermaid
flowchart TD
    A[MP4 file or directory] --> B[CLI - argparse]
    B --> C[Conversion engine]
    C --> D[FFprobe - audio duration]
    C --> E[FFmpeg - audio encoding]
    D --> F[Rich progress and ETA]
    E --> F
    E --> G[Temporary MP3]
    G --> H[Safe output publication]
    H --> I[Audio-only MP3]
    B --> J[Conversion summary]
    classDef core fill:#1E3A5F,stroke:#64748B,color:#FFFFFF
    classDef process fill:#0F766E,stroke:#14B8A6,color:#FFFFFF
    classDef data fill:#475569,stroke:#94A3B8,color:#FFFFFF
    classDef output fill:#166534,stroke:#4ADE80,color:#FFFFFF
    class B,C core
    class D,E,F,H process
    class A,G data
    class I,J output
```

The CLI coordinates input discovery, duration probing, conversion and reporting. The conversion engine invokes external executables through Python subprocesses.

## Getting started

Requires Python 3.13+, [uv](https://docs.astral.sh/uv/) and [FFmpeg](https://ffmpeg.org/download.html) with FFprobe and the libmp3lame encoder available on PATH.

On Windows, install FFmpeg using PowerShell:

```powershell
winget install --id Gyan.FFmpeg --exact
```

Open a new terminal after installation. On Linux or macOS, install FFmpeg using your system package manager.

From the repository root:

```powershell
ffmpeg -version
ffprobe -version
uv sync --locked
uv run mp4-to-mp3 --help
```

## Usage

```powershell
# Single file
uv run mp4-to-mp3 "video.mp4"

# All MP4 files directly inside a directory
uv run mp4-to-mp3 "videos"

# Custom output directory and bitrate
uv run mp4-to-mp3 "videos" --output "audio" --bitrate 320k
```

| Argument | Default | Description |
| --- | --- | --- |
| `source` | Required | Existing MP4 file or directory (non-recursive) |
| `--output` | Source directory | Destination directory |
| `--bitrate` | `192k` | MP3 bitrate |
| `--help` | — | Display usage |

Supported bitrates (kbps): 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320. Include the `k` suffix.

## Conversion process

```mermaid
flowchart TD
    A[Discover and validate input] --> P[Probe all candidate files]
    P --> B[Select next candidate]
    B --> C{Valid audio duration?}
    C -->|Yes| D[Encode first audio stream]
    C -->|No| H[Record failure]
    D --> E{Encoding successful?}
    E -->|Yes| F[Publish without overwrite]
    E -->|No| H
    F -->|Success| G[Record completion]
    F -->|Failure| H
    G --> I{More files?}
    H --> I
    I -->|Yes| B
    I -->|No| J[Final summary]
    classDef core fill:#1E3A5F,stroke:#64748B,color:#FFFFFF
    classDef process fill:#0F766E,stroke:#14B8A6,color:#FFFFFF
    classDef output fill:#166534,stroke:#4ADE80,color:#FFFFFF
    class A,C,E,I core
    class B,D,F process
    class G,J output
```

The CLI probes candidate files before conversion. Each output is encoded in a temporary directory on the destination filesystem and published only after successful encoding. Existing outputs are not replaced. A failed batch returns a nonzero exit status.

## Audio-only verification

MP4 is a container that may hold video, audio and other streams. For example, an MP4 may contain H.264 video and AAC audio. The tool selects the first audio stream and re-encodes it as MP3 rather than copying the original compressed audio.

```powershell
ffprobe -v error -show_entries stream=codec_name,codec_type -of json "audio/video.mp3"
```

Expected stream information:

```json
{"streams": [{"codec_name": "mp3", "codec_type": "audio"}]}
```

There should be exactly one audio stream and no video stream, including attached artwork.

## Progress and ETA

FFprobe supplies audio durations; FFmpeg reports processed audio time. Rich estimates remaining time from observed progress. Overall progress is weighted by audio duration, not file count. Failed conversion jobs count as resolved work; files that fail probing are excluded from the duration denominator. Initial probing is not included in the progress display. ETA is approximate and may be unavailable at startup.

## Development and CI

```powershell
uv sync --locked
uv run ruff check .
uv run ruff format --check .
uv run pytest -v
uv build
```

GitHub Actions runs linting, formatting, tests, a CLI smoke test and package build on Windows, Linux and macOS with Python 3.13. Integration tests generate their own media fixtures locally; no downloaded sample media is required. See [DECISIONS.md](DECISIONS.md) for technical decisions.

## Limitations

- Only MP4 input and the first audio stream are supported; directory processing is non-recursive.
- Lossy audio transcoding may reduce quality; higher bitrates cannot restore lost information.
- Files without a measurable audio duration are rejected.
- Safe publication requires hard-link support on the output filesystem (for example, NTFS or ext4; not FAT32/exFAT).
- Some legacy Windows terminals may not render progress-bar glyphs correctly.
- Media is processed locally. Use only media you are authorized to convert.

## License

Distributed under the [Apache License 2.0](LICENSE). FFmpeg and its codecs are separately licensed external dependencies and are not bundled with this project.
