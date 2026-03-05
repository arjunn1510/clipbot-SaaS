# 🎬 AI Football Highlight Editor – Project Snapshot

## 👤 Developer
Arjun Kumar  
B.Tech IT – Building advanced AI automation system  
Goal: Monetizable hybrid AI highlight + analysis engine

---

# 🧠 PROJECT VISION

Build the most advanced AI-powered football highlight editor that:

- Extracts best moments automatically
- Uses accurate timestamps (Whisper)
- Applies intelligent highlight selection (Hybrid Rule + Gemini)
- Converts to 9:16 reels format
- Adds subtitles automatically
- Adds AI voice commentary
- Adds background music
- Reduces copyright risk using transformative editing
- Supports multi-highlight extraction
- Can scale to automated content engine

---

# 🏗 CURRENT WORKING PIPELINE

Download Video (yt-dlp)
→ Extract Audio (FFmpeg)
→ Transcribe with Whisper (accurate timestamps)
→ Save segments.json
→ Rule-based scoring (keyword filtering)
→ Gemini 2.5 Flash final selection
→ Save best_segment.json
→ Cut clip using FFmpeg
→ Apply padding (15s before, ~30s after)
→ Export highlight.mp4

---

# ✅ CURRENT FEATURES IMPLEMENTED

- yt-dlp video download
- FFmpeg installed & working
- Whisper transcription with accurate timestamps
- segments.json generation
- Hybrid highlight selection:
    - Negative keyword filtering (offside, wide, ruled out)
    - Strong goal indicator boost
    - Red card detection
    - Emotional scoring (!)
    - Gemini final decision
- Dynamic padding logic (15s before goal)
- Clip generation working
- 9:16 vertical conversion working
- segments.json and best_segment.json generated correctly

---

# ⚠ CURRENT STATE

- Broadcast audio removed intentionally (-an)
- No AI voiceover integrated yet
- No background music mixed yet
- No styled subtitle burn-in yet
- Multi-highlight extraction not fully automated yet

---

# 📂 FILE STRUCTURE

youtube-clipper-bot/
│
├── assets/
│   ├── video.mp4
│   ├── audio.wav
│   ├── segments.json
│   ├── best_segment.json
│   ├── highlight.mp4
│   └── subtitles.srt
│
├── scripts/
│   ├── download_video.py
│   ├── extract_audio.py
│   ├── transcribe_whisper.py
│   ├── select_best_segment.py
│   ├── cut_highlight.py
│   ├── generate_srt.py
│   └── segment_transcript.py
│
├── .env
└── PROJECT_STATE.md

---

# 🎯 NEXT DEVELOPMENT GOALS (HYBRID STRATEGY)

### Phase 1 – Audio Upgrade
- Generate AI commentary using Gemini
- Convert commentary to speech (TTS)
- Mix background music
- Replace broadcast audio completely

### Phase 2 – Visual Upgrade
- Styled subtitles (modern reel style)
- Dynamic zoom effect
- Freeze-frame breakdown
- Text overlays

### Phase 3 – Intelligence Upgrade
- Multi-highlight extraction (Top 3)
- Auto ranking system
- Tactical breakdown generation
- Auto title + description generation

### Phase 4 – Automation & Monetization
- Auto reel render pipeline
- Batch highlight generation
- SEO title generation
- Upload automation (optional)

---

# 💰 MONETIZATION STRATEGY

Hybrid Model:
- Highlight + AI commentary (transformative editing)
- Reduce copyright risk
- Avoid pure repost format
- Build analytical sports brand
- Long-term: sponsorship + automation SaaS potential

---

# 🔧 TECH STACK

- Python 3.13
- yt-dlp
- FFmpeg
- OpenAI Whisper (local)
- Google Gemini 2.5 Flash API
- dotenv
- JSON pipeline storage

---

# 🚀 LONG-TERM GOAL

Convert this into:

AI Sports Content Engine  
→ Fully automated highlight editor  
→ Scalable content production system  
→ Monetizable YouTube brand  
→ Possible SaaS tool in future  

---

END OF SNAPSHOT
