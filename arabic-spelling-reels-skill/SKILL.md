---
name: arabic-spelling-reels
description: >-
  End-to-end production workflow for educational Arabic vertical Reels/Shorts/TikTok videos
  (1080x1920, 9:16) correcting common Arabic spelling mistakes using HyperFrames, Gemini TTS
  (1.0x natural pace), Whisper word-level audio-visual synchronization, real physical foley SFX,
  and classical Arabic linguistic references.
---

# Arabic Spelling Reels Production Skill (`arabic-spelling-reels`)

> Created by **Mohammed Al-Basrawi (`@mohammed94albasrawi`)**

An end-to-end agent skill for producing publication-grade, RTL Arabic educational vertical videos (`1080×1920`, `9:16`, `< 60s`) with millisecond-accurate audio-visual synchronization, verified linguistic rules, and zero-lint-error HyperFrames compositions.

---

## 1. Configuration (Set Once Per User / Channel)

Before starting Episode 1 in a new workspace, ask the user (or read from their project `config.json`):
- **`<PROJECT_DIR>`:** Root folder for the series (e.g., `./arabic-spelling-reels`).
- **`<CHANNEL_HANDLE>`:** Creator watermark handle (e.g., `@your_handle`).
- **`<PRIMARY_REFERENCES>`:** Preferred linguistic references (default: classical lexicons like *لسان العرب*, *كتاب العين*, *قواعد الإملاء* by Abd al-Salam Harun, and Arab language academies such as *المجمع العلمي العراقي* and *مجمع اللغة العربية*).
- **`<VOICE_ENGINE>`:** Default is Gemini TTS (`gemini-3.8-flash-tts`, voice `Charon`, natural `1.0×`), or any local TTS engine (e.g., VoiceStudio).

### Recommended Project Structure
```text
<PROJECT_DIR>/
├── data/
│   └── errors.json          # Verified linguistic database (prevents topic repetition)
├── library/
│   ├── 01_music/            # Subtle royalty-free ambient BGM tracks
│   ├── 02_infographics/     # Creator-supplied infographics / custom icons
│   ├── 03_manuscripts/      # Verified manuscript pages (no AI scholar portraits)
│   └── 04_books_pdf/        # Linguistic reference PDFs
└── episodes/
    └── ep01-<slug>/         # One isolated HyperFrames project per episode
        ├── index.html
        ├── hyperframes.json
        ├── compositions/    # s1..s5 <template> scenes
        ├── assets/
        │   ├── fonts/       # Amiri-Bold.ttf, IBMPlexSansArabic-*.ttf
        │   ├── icons/
        │   └── audio/       # vo.wav, bgm_ambient.wav, sfx/*.wav
        ├── snapshots/       # Visual QA frames + contact-sheet.jpg
        └── output/          # Final 30fps H.264 MP4
```

---

## 2. Unbreakable Editorial & Technical Rules

1. **Reference Verification First:** Never display a linguistic rule, example, or statistic on screen before verifying it against authoritative Arabic references. Store each verified entry in `data/errors.json` with `"verified": true`.
2. **Draft Before Render:** Always present the episode draft (title, visual style, 5-scene script, and verified references) and wait for explicit user approval before generating voiceover or rendering.
3. **100% Natural `1.0×` Voice Speed — Under 60 Seconds:**
   - **Never** speed up narration (`atempo` is forbidden).
   - If raw TTS exceeds 60s due to long pauses, trim **only dead silences (`>= 150ms`)** using `scripts/generate_vo_and_sync.py`. If the spoken script itself exceeds ~56s, split the episode into Part 1 & Part 2.
4. **Word-Level Audio-Visual Sync (Never Estimate by Character Length):**
   - Run `scripts/generate_vo_and_sync.py` to produce `timings_words.json` using `faster-whisper` (`word_timestamps=True`).
   - Lock every scene `data-start`, GSAP `fromTo` entrance, and foley SFX trigger to the exact measured word timestamp.
5. **Linguistic & Cultural Sensitivity Guardrails:**
   - Proofread any user-supplied or AI-generated infographic carefully before using it (e.g., verify hemzat wasl vs. qat' such as `افْصِلْها` vs. `إفْصِلْها`).
   - **Never** place a strikethrough slash across sacred words or لفظ الجلالة (`الله`); use a clean `✕` badge beside the incorrect phrase instead.
   - Never use AI-generated portraits of classical scholars or religious figures; use clean typography cards or verified manuscripts.
6. **Clean Arabic Typography & Real Foley Audio:**
   - Use clear RTL Arabic fonts (`Amiri Bold` for headlines/examples + `IBM Plex Sans Arabic` for UI/labels).
   - Leave `40px–54px` clearance above `Amiri Bold` headlines so stacked Arabic diacritics (shadda + tanween/damma/sukun) never collide with kickers or badges.
   - Use real physical foley SFX (`page_turn`, `card_settle`, `key_tap`, `shutter`, `stamp`) — avoid game-like bloops or cartoon chimes.

---

## 3. Step-by-Step Production Workflow

### Step 1: Topic, Verification & Draft
1. Check `data/errors.json` to avoid repeating previous topics.
2. Verify all rules and examples against classical/academic Arabic sources and append the new entry to `data/errors.json`.
3. Present the 5-scene draft (Hook → Core Breakdown → Extra Cases/Examples → Golden Rule + References → Comment Quiz + Outro) and wait for approval.

### Step 2: Generate `1.0×` Voiceover & Word Timestamps
1. Save the approved scene texts into `<ep>/scenes.json` (`[{"id": "s1_...", "text": "..."}, ...]`).
2. Run:
   ```bash
   python scripts/generate_vo_and_sync.py --ep-dir "<ep>" --scenes "<ep>/scenes.json"
   ```
3. Use `timings_words.json` to lock every scene boundary and GSAP tween offset to the exact spoken word.

### Step 3: Build HyperFrames Composition
Follow [references/visual-styles.md](references/visual-styles.md) for the exact HyperFrames `0.9.33` `<template>` contract (`#root` selector + `data-composition-id` + `window.__timelines`) and proven visual style presets (*Emerald Infographic Editorial*, *Ink Press*, *Editorial Collage / Flat UI*).

### Step 4: Lint, Visual QA & Render
1. Lint (`0` errors required):
   ```bash
   npx --no-install hyperframes lint --json
   ```
2. Snapshot & visual inspection:
   ```bash
   npx --no-install hyperframes snapshot -o snapshots
   ```
   Inspect every captured frame visually for Arabic letter connection, diacritic clearance, icon alignment, and mobile readability (`>= 32px` auxiliary text, `>= 56px` headlines).
3. Render `30fps` MP4:
   ```bash
   npx --no-install hyperframes render --fps 30 -o output/epNN-<slug>.mp4
   ```
4. Verify with `ffprobe` (`1080×1920`, `30fps`, `h264`, `aac 48kHz stereo`, duration `< 60s`).
5. Deliver final MP4 + ready-to-copy **YouTube Shorts** and **Instagram Reels** titles, descriptions, hashtags, and an interactive comment quiz.
