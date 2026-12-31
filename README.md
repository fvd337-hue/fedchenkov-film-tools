# Fedchenkov Film Tools

Independent, local-first post-production utilities for editors and filmmakers. No cloud account, client footage, commercial LUTs or proprietary plugin binaries are included.

## Initial version

- Time Trail: temporal streaks from real neighboring frames and directional convolution, with a soft adjustable region. Includes matched before/after views. Standalone Python tool, not an OFX plugin.
- Media Audit: sampled decoded RGB/luma statistics, plus optional integrated loudness and true-peak measurement using FFmpeg. These are diagnostic cues, not a substitute for calibrated scopes or listening.
- Workflow guide: practical color, editing and sound decisions.

## Installation

Python 3.10+ and FFmpeg with libx264 and loudnorm are required. OpenCV and NumPy are installed into a virtual environment:

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

On Windows use the appropriate virtual environment activation and FFmpeg on PATH.

## Examples

    python time_trail.py input.mp4 trail.mp4 --duration 4 --fps 25 --width 720 --height 1280 --strength 1.4 --history 6 --length 0.18
    python media_audit.py input.mp4 --samples 12 --audio
    python smoke_test.py

Time Trail exports the processed video, a same-grade unprocessed version and a side-by-side comparison. Output is silent, 8-bit SDR H.264. Source framing is preserved with fit/padding. Supply an SDR display-referred input, not untransformed log/HDR. Existing output paths are not overwritten. Use a short excerpt first.

See [WORKFLOW.md](WORKFLOW.md) for editorial and color guidance.

## Roadmap

Optical prism/refraction utilities, shot-change and rhythm analysis, richer scopes, and audio quality reports. These are planned, not present in the initial release.

## Contributions

Start with a clear reproduction, a synthetic or rights-cleared sample, expected behavior and OS/version details. Do not upload client footage, credentials, private brand assets, or paid effect packs. This project is released under the [MIT License](LICENSE). Third-party dependencies retain their own licenses. This is an early prototype; feedback and reproducible bug reports are welcome.
