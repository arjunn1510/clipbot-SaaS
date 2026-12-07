# ClipBot

Turns a full football match video into short vertical goal reels with AI-written, AI-voiced commentary.

[![CI](https://github.com/arjunn1510/clipbot-SaaS/actions/workflows/ci.yml/badge.svg)](https://github.com/arjunn1510/clipbot-SaaS/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

## Demo

Demo video: [link coming soon]

<!-- ![ClipBot demo](assets/demo.gif) -->

## Problem and motivation

Football highlights are posted as 9:16 shorts, but cutting them from a 90-minute broadcast by hand
means scrubbing for goals, cropping and adding voice-over. ClipBot automates that whole loop: give
it a YouTube link or a video file and it returns up to three ready-to-post goal reels.

## How it works

```mermaid
flowchart LR
    A[YouTube URL<br/>or local file] --> B[Download<br/>yt-dlp]
    B --> C[Extract audio<br/>FFmpeg, 16 kHz WAV]
    C --> D[Transcribe<br/>Whisper]
    D --> E[Score and rank<br/>keyword scoring]
    E -->|top 3 goals| F[Cut 9:16 clip<br/>FFmpeg]
    F --> G[Write commentary<br/>Gemini]
    G --> H[Voice it<br/>edge-tts]
    H --> I[Mix voice + music<br/>FFmpeg]
    I --> J[final_reel_N.mp4]
```

1. **Download**: yt-dlp fetches the match as MP4 (YouTube only).
2. **Extract audio**: FFmpeg writes 16 kHz mono WAV, the format Whisper expects.
3. **Transcribe**: Whisper turns the broadcast commentary into timestamped text segments.
4. **Detect goals**: each segment is scored on commentary phrases ("back of the net" +12,
   "goal" +6, hype words +3, scorelines like "2-1" +8, exclamation marks +2). Phrases such as
   "offside", "disallowed" or "VAR check" veto a segment. The top 3 segments that are at least
   180 s apart are kept, so a goal and its replays are not picked twice.
5. **Cut**: for each goal, FFmpeg cuts from about 27 s before to 35 s after the commentator's
   reaction, crops off the scoreboard and reframes to 1080x1920.
6. **Commentary**: Gemini writes a short script from the transcript around the goal, in one of
   three styles: `hype`, `tactical` or `dramatic`.
7. **Voice**: edge-tts (Microsoft neural voices) reads the script aloud.
8. **Mix**: FFmpeg lays the voice over a looped background track at low volume.

A FastAPI backend runs this as a background job, and a Next.js page lets you paste a link,
watch progress per stage and download the reels.

## Tech stack

| Component | Choice | Why |
|---|---|---|
| Speech-to-text | OpenAI Whisper (`base`) | Timestamped transcripts of noisy broadcast audio, runs locally on CPU |
| Goal detection | Keyword scoring (pure Python) | Commentators reliably describe goals; no labelled training data needed |
| Commentary | Google Gemini 2.5 Flash | Fast and cheap for short creative text |
| Text-to-speech | edge-tts | Natural neural voices without an API key |
| Video | FFmpeg / ffprobe | Industry standard for cutting, cropping and audio mixing |
| Download | yt-dlp | The maintained way to fetch YouTube videos |
| API | FastAPI + Pydantic | Request validation and background tasks with little code |
| Config | pydantic-settings | Typed settings from env vars / `.env`, secrets kept as `SecretStr` |
| Frontend | Next.js 16, React 19, Tailwind, Framer Motion | Upload page with a live progress bar |
| Tooling | uv, ruff, pytest, GitHub Actions | Locked dependencies, lint + format, fast tests on every push |

## Installation

**Prerequisites:** Python 3.11+, [uv](https://docs.astral.sh/uv/), FFmpeg on your `PATH`,
Node.js 20+ (only for the web UI), and a [Gemini API key](https://aistudio.google.com/apikey).

```bash
# FFmpeg: pick one
winget install Gyan.FFmpeg      # Windows
brew install ffmpeg             # macOS
sudo apt install ffmpeg         # Debian / Ubuntu

git clone https://github.com/arjunn1510/clipbot-SaaS.git
cd clipbot-SaaS/backend
uv sync                         # creates .venv from uv.lock
cp .env.example .env            # then set GOOGLE_API_KEY
```

Without uv: `python -m venv .venv`, activate it, then `pip install -e .`.

**Background music:** ClipBot ships no music. Put a few royalty-free `.mp3` files in
`backend/assets/music/<mode>/` (for example `backend/assets/music/hype/`), or point `MUSIC_DIR`
at your own folder.

Whisper downloads its model (about 140 MB for `base`) on the first run.

On Linux, uv installs CPU-only PyTorch to keep the install small. For an NVIDIA GPU, remove the
`[tool.uv.sources]` and `[[tool.uv.index]]` tables from `backend/pyproject.toml` and run `uv lock`.

**Web UI (optional):**

```bash
cd frontend
npm ci
cp .env.example .env.local      # NEXT_PUBLIC_API_URL, defaults to http://127.0.0.1:8000
```

## Usage

### Command line

```bash
cd backend
uv run clipbot "https://www.youtube.com/watch?v=VIDEO_ID"
uv run clipbot path/to/match.mp4 --job-id barca-vs-real
COMMENTARY_MODE=dramatic MAX_GOALS=1 uv run clipbot match.mp4
```

Logs go to stderr. The paths of the finished reels are printed to stdout, one per line. Every
intermediate file (audio, `segments.json`, `ranked_segments.json`, clips) is kept in
`backend/assets/<job-id>/` for inspection.

### API + web UI

```bash
cd backend && uv run uvicorn clipbot.api:app      # http://127.0.0.1:8000/docs
cd frontend && npm run dev                        # http://localhost:3000
```

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/create-reel` | Body `{"url": "<YouTube URL>"}`. Starts a job, returns `job_id` |
| `GET` | `/status/{job_id}` | Status, progress %, current stage and per-stage state |
| `GET` | `/download-reel/{job_id}/{index}` | One finished reel (0-based index) |
| `GET` | `/download-all/{job_id}` | All reels as a zip |

## Configuration

Set these as environment variables or in `backend/.env`. Only `GOOGLE_API_KEY` is required.

| Variable | Default | What it does |
|---|---|---|
| `GOOGLE_API_KEY` | (none) | Gemini API key |
| `OUTPUT_DIR` | `backend/assets` | Where job folders are written |
| `MUSIC_DIR` | `backend/assets/music` | Background music, one sub-folder per commentary mode |
| `COMMENTARY_MODE` | `hype` | `hype`, `tactical` or `dramatic` |
| `MAX_GOALS` | `3` | Maximum reels per video |
| `MIN_GOAL_GAP_S` | `180` | Minimum seconds between two picked goals (filters replays) |
| `REACTION_SHIFT_S` | `2.5` | How far the goal moment is before the commentator's reaction |
| `PADDING_BEFORE_S` / `PADDING_AFTER_S` | `25` / `35` | Clip length around the goal |
| `COMMENTARY_LEAD_S` | `3` | AI voice starts this many seconds before the end of the pre-goal padding |
| `MUSIC_VOLUME` | `0.18` | Background music level (1.0 = original) |
| `SCOREBOARD_CROP_PX` | `110` | Pixels cut from the top to remove the scoreboard |
| `CROP_WIDTH_RATIO` / `CROP_LEFT_SHIFT_PX` | `0.8` / `50` | Width and horizontal offset of the portrait crop |
| `WHISPER_MODEL` | `base` | `tiny`, `base`, `small`, `medium` or `large` |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Gemini model name |
| `TTS_VOICE` | `en-US-GuyNeural` | Any voice from `edge-tts --list-voices` |
| `FFMPEG_PATH` / `FFPROBE_PATH` | `ffmpeg` / `ffprobe` | Binaries to call |
| `FFMPEG_TIMEOUT_S` / `GEMINI_TIMEOUT_S` | `1800` / `60` | Timeouts for external calls |
| `CORS_ORIGINS` | `["http://localhost:3000"]` | Origins allowed to call the API |

## Project structure

```
clipbot-SaaS/
├── backend/
│   ├── src/clipbot/
│   │   ├── config.py         # typed settings from env / .env
│   │   ├── pipeline.py       # orchestrates the stages, reports progress via a callback
│   │   ├── download.py       # yt-dlp, YouTube extractors only
│   │   ├── audio.py          # audio extraction for Whisper
│   │   ├── transcribe.py     # Whisper, model loaded once per process
│   │   ├── scoring.py        # goal detection: keyword scoring and ranking (pure functions)
│   │   ├── commentary.py     # Gemini prompts and call
│   │   ├── tts.py            # edge-tts with retries
│   │   ├── editing.py        # cut, crop, music choice, audio mix
│   │   ├── ffmpeg.py         # one wrapper for ffmpeg/ffprobe: timeouts and readable errors
│   │   ├── api.py            # FastAPI app and in-memory job store
│   │   ├── cli.py            # `clipbot` command
│   │   └── logging_setup.py
│   ├── tests/                # pytest, all external tools mocked
│   ├── pyproject.toml
│   └── uv.lock
├── frontend/                 # Next.js upload page and progress tracker
├── .github/workflows/ci.yml  # ruff + pytest (Python 3.11 and 3.13), eslint + tsc
├── Makefile
└── LICENSE
```

## Testing

```bash
cd backend
uv run pytest            # about 1 s, no network, FFmpeg or GPU needed
uv run ruff check .      # lint
uv run ruff format .     # format

cd ../frontend
npm run lint && npx tsc --noEmit
```

The suite includes a **golden-trace test**: the whole pipeline runs with yt-dlp, FFmpeg,
Whisper, Gemini and edge-tts replaced by recorders, and the exact sequence of commands, prompts
and progress updates is compared with a recorded fixture. That is how the refactor into modules
was verified to change nothing. Other tests cover the scoring rules, config loading, failure
paths (missing FFmpeg, bad video, empty Gemini reply, TTS retries), URL validation and the API.

## Design decisions and challenges

- **Detect goals from the commentary, not the pixels.** A vision model would need labelled
  footage and a GPU. Commentators announce goals in predictable words, so scoring Whisper
  segments finds them on a CPU in seconds. Two problems needed handling. First, the transcript
  timestamp is the *reaction*, which lags the goal, so clips are shifted back by
  `REACTION_SHIFT_S`. Second, broadcasts replay goals and the commentator repeats the words, so
  picks must be at least 180 s apart. Disallowed goals are vetoed by phrases like "offside" and
  "VAR check".
- **Testing a pipeline built from external tools.** Nothing in the pipeline is pure: it calls
  FFmpeg, a speech model, an LLM and a TTS service. Instead of fixture videos, the tests record
  the *calls* the pipeline makes, which is fast, deterministic and catches any change in a
  command or prompt. The scoring logic was refactored into pure functions so it is tested
  directly.
- **The pipeline doesn't know about the web layer.** It reports progress through a callback, so
  the same code serves the API (which stores progress in the job record) and the CLI (which
  ignores it). All tunables live in one typed `Settings` object instead of constants spread
  across files.
- **Untrusted URLs.** yt-dlp can fetch from well over a thousand sites, so an open URL field would
  let anyone make the server download arbitrary content. The API accepts only YouTube hosts. It
  rejects inputs where URL parsers disagree (backslashes, userinfo, ports), then passes on a URL
  rebuilt from the parsed parts. As a second layer, yt-dlp itself is limited to its YouTube
  extractors.

## Limitations and future work

- **Heuristic, not learned.** The keyword list is English-only and hand-weighted, and there is
  no labelled evaluation set, so precision and recall are not measured. The next step would be to
  label goal and non-goal segments from a few matches, measure the current scorer, then try a
  small text classifier and crowd-noise loudness as an extra signal.
- **Goals only.** Saves, red cards and near-misses are not detected.
- **Fixed crop.** The portrait crop is a fixed window tuned for one scoreboard layout. It does not
  track the ball, so action at the edge of the frame can be cut off.
- **Single-process jobs.** Jobs live in memory and run inside the API process, so they are lost
  on restart and the API cannot be scaled to several workers. A queue (Redis with RQ or Celery)
  would fix this.
- **No authentication and no clean-up.** The API is meant for local use, and job folders are
  never deleted.
- **Slow on CPU.** Transcribing a full match with Whisper is the slowest stage; faster-whisper or a
  GPU would speed it up.
- **External services.** edge-tts uses Microsoft's public Edge endpoint, which can change
  without notice. Background music must be supplied by you, with licensing in mind.

## License

[MIT](LICENSE)
