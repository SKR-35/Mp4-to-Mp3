# Technical Decisions

## DEC-001 — Direct FFmpeg integration
Use FFmpeg and FFprobe through subprocess for minimal dependencies and direct stream and progress control. Both executables must be installed separately.

## DEC-002 — Audio-only output
Select the first audio stream; exclude video, subtitles, data streams, source metadata and chapters. Default bitrate: 192 kbps.

## DEC-003 — Sequential batch processing
Process files sequentially for predictable resource usage and progress tracking. Planned for Phase 2.

## DEC-004 — Non-destructive conversion
Preserve source files and prevent overwriting existing output files. Failed conversions may currently leave partial output; safe publication is planned.
