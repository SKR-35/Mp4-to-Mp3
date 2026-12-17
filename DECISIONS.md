# Technical Decisions

## DEC-001 — Direct FFmpeg integration
Use FFmpeg and FFprobe through subprocess for minimal dependencies and direct stream and progress control. Both executables must be installed separately.

## DEC-002 — Audio-only output
Select the first audio stream; exclude video, subtitles, data streams, source metadata and chapters. Default bitrate: 192 kbps.

## DEC-003 — Sequential batch processing
Process files sequentially for predictable resource usage and progress tracking.

## DEC-004 — Non-destructive conversion
Preserve source files and prevent overwriting existing output files. Encode into a temporary directory on the output filesystem, then publish via a hard link without overwriting existing files. Filesystems without hard-link support fail safely.

## DEC-005 — CLI defaults
Use argparse with non-recursive, sequential batch processing. Default output is beside the source. Continue after per-file failures and return a nonzero exit status if any conversion fails. Use standard MPEG-1 Layer III bitrates and a 44.1 kHz output sample rate to support the selected bitrate range.

## DEC-006 — Duration-weighted progress
Probe the first audio stream before encoding and consume FFmpeg out_time_us updates.
Rich estimates remaining time from observed progress. Overall progress measures resolved
work, including failed jobs; probe failures are reported separately and excluded from
its duration denominator. Files without a measurable audio duration fail explicitly.
