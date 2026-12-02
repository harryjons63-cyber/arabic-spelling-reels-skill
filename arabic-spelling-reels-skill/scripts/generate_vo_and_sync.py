"""
1.0x Arabic TTS Generator + Dead-Silence Trimmer + Whisper Word-Timestamp Syncer
Part of the Arabic Spelling Reels Skill (by @mohammed94albasrawi).

Requirements:
  - Python 3.10+
  - ffmpeg on PATH
  - GEMINI_API_KEY environment variable
  - Optional (recommended for exact word-level sync): pip install faster-whisper numpy

Usage:
  python generate_vo_and_sync.py --ep-dir "./episodes/ep01-example" --scenes "./episodes/ep01-example/scenes.json"

scenes.json format:
  [
    {"id": "s1_hook", "text": "..."},
    {"id": "s2_rule", "text": "..."}
  ]

Outputs inside <ep-dir>:
  - assets/audio/vo_raw.wav
  - assets/audio/vo.wav  (100% natural 1.0x speech speed, loudness-normalized -16 LUFS, 48kHz stereo)
  - timings_words.json   (exact word-level Arabic timestamps + scene break timestamps)
"""

import argparse
import base64
import json
import math
import os
import pathlib
import struct
import subprocess
import urllib.error
import urllib.request
import wave


def call_gemini_tts(model: str, text: str, voice: str = "Charon") -> bytes:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is missing from environment variables.")

    payload = {
        "model": model,
        "input": [
            {
                "type": "user_input",
                "content": [
                    {
                        "type": "text",
                        "text": text,
                        "annotations": [
                            {
                                "type": "speech_metadata",
                                "style": (
                                    "authoritative, warm, articulate Modern Standard Arabic male narrator, "
                                    "crisp engaging documentary pace, clear pauses between paragraphs"
                                ),
                            }
                        ],
                    }
                ],
            }
        ],
        "response_format": {"type": "audio"},
        "generation_config": {"speech_config": [{"voice": voice}]},
    }
    req = urllib.request.Request(
        "https://generativelanguage.googleapis.com/v1beta/interactions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        body = json.loads(resp.read().decode("utf-8"))

    for step in body.get("steps", []):
        if step.get("type") == "model_output":
            for c in step.get("content", []):
                if c.get("type") == "audio" and c.get("data"):
                    return base64.b64decode(c["data"])
    raise RuntimeError(f"No audio payload returned. Keys: {list(body.keys())}")


def trim_excess_silences(
    raw_wav: pathlib.Path,
    out_wav: pathlib.Path,
    num_scene_breaks: int,
    intra_ms: int = 12,
    break_ms: int = 34,
) -> list[float]:
    """Trim ONLY dead silences >= 150ms while preserving 100% natural 1.0x speech speed."""
    with wave.open(str(raw_wav), "rb") as wf:
        sr, ch, sw, nframes = wf.getframerate(), wf.getnchannels(), wf.getsampwidth(), wf.getnframes()
        raw = wf.readframes(nframes)

    samples = list(struct.unpack(f"<{nframes * ch}h", raw))
    mono = samples[::ch]
    win = int(sr * 0.01)  # 10ms window
    rms = [
        math.sqrt(sum(s * s for s in mono[i : i + win]) / max(1, len(mono[i : i + win])))
        for i in range(0, len(mono), win)
    ]
    thresh = max(rms) * 0.04

    silences = []
    in_sil, s0 = False, 0
    for idx, v in enumerate(rms):
        if v < thresh:
            if not in_sil:
                in_sil, s0 = True, idx
        else:
            if in_sil:
                dur = (idx - s0) * 0.01
                if dur >= 0.15:
                    silences.append((s0, idx, dur))
                in_sil = False
    if in_sil:
        silences.append((s0, len(rms), (len(rms) - s0) * 0.01))

    internal = [s for s in silences if s[0] > 100 and s[1] < len(rms) - 100]
    scene_breaks = set(sorted(internal, key=lambda x: -x[2])[:num_scene_breaks])

    out_samples = [0] * int(sr * 0.15) * ch
    cursor = 0
    sb_times = []
    for s0, s1, dur in silences:
        sf, ef = cursor * win, s0 * win
        if ef > sf:
            out_samples.extend(samples[sf * ch : ef * ch])
        if s0 == 0:
            cursor = s1
            continue
        if s1 >= len(rms) - 5:
            keep = min(s1 - s0, 20)
            out_samples.extend(samples[s0 * win * ch : (s0 + keep) * win * ch])
            cursor = s1
            continue
        is_sb = (s0, s1, dur) in scene_breaks
        keep = min(s1 - s0, break_ms if is_sb else intra_ms)
        h1 = keep // 2
        h2 = keep - h1
        seg1 = samples[s0 * win * ch : (s0 + h1) * win * ch]
        seg2 = samples[(s1 - h2) * win * ch : s1 * win * ch]
        fade = min(int(sr * 0.005), len(seg1) // ch, len(seg2) // ch)
        for fi in range(fade):
            g = (fade - fi) / float(fade)
            for c in range(ch):
                seg1[len(seg1) - (fade - fi) * ch + c] = int(seg1[len(seg1) - (fade - fi) * ch + c] * g)
                seg2[fi * ch + c] = int(seg2[fi * ch + c] * (1.0 - g))
        out_samples.extend(seg1)
        if is_sb:
            sb_times.append(round(len(out_samples) / (sr * ch), 2))
        out_samples.extend(seg2)
        cursor = s1

    if cursor * win < nframes:
        out_samples.extend(samples[cursor * win * ch :])

    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(ch)
        wf.setsampwidth(sw)
        wf.setframerate(sr)
        wf.writeframes(struct.pack(f"<{len(out_samples)}h", *out_samples))

    return sb_times


def detect_rms_bursts(wav_path: pathlib.Path) -> tuple[float, list[dict]]:
    """Zero-dependency 20ms RMS speech-burst detector (fallback if faster-whisper is not installed)."""
    with wave.open(str(wav_path), "rb") as wf:
        sr, ch, nframes = wf.getframerate(), wf.getnchannels(), wf.getnframes()
        dur = nframes / float(sr)
        raw = wf.readframes(nframes)

    samples = struct.unpack(f"<{nframes * ch}h", raw)
    mono = samples[::ch]
    win = int(sr * 0.02)
    rms_vals = [
        math.sqrt(sum(s * s for s in mono[i : i + win]) / max(1, len(mono[i : i + win])))
        for i in range(0, len(mono), win)
    ]
    thresh = max(rms_vals) * 0.04
    bursts = []
    in_speech, start_i, sil_count = False, 0, 0
    for idx, val in enumerate(rms_vals):
        if val >= thresh:
            if not in_speech:
                in_speech, start_i = True, idx
            sil_count = 0
        elif in_speech:
            sil_count += 1
            if sil_count >= 9:  # 180ms
                end_i = idx - sil_count + 1
                bursts.append({
                    "id": len(bursts) + 1,
                    "start": round(start_i * 0.02, 2),
                    "end": round(end_i * 0.02, 2),
                })
                in_speech, sil_count = False, 0
    if in_speech:
        bursts.append({
            "id": len(bursts) + 1,
            "start": round(start_i * 0.02, 2),
            "end": round(len(rms_vals) * 0.02, 2),
        })
    return round(dur, 2), bursts


def run_whisper_sync(wav_path: pathlib.Path, out_json: pathlib.Path, sb_times: list[float], model_size: str = "small"):
    """Run faster-whisper with ffmpeg float32 PCM pipe (bypasses PyAV version mismatches)."""
    try:
        import numpy as np
        from faster_whisper import WhisperModel
    except ImportError:
        dur, bursts = detect_rms_bursts(wav_path)
        out_json.write_text(
            json.dumps({"duration": dur, "scene_breaks": sb_times, "bursts": bursts, "words": []}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print(f"faster-whisper not installed; saved {len(bursts)} RMS speech bursts to {out_json}")
        return

    proc = subprocess.run(
        ["ffmpeg", "-i", str(wav_path), "-f", "f32le", "-acodec", "pcm_f32le", "-ac", "1", "-ar", "16000", "-"],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        check=True,
    )
    audio = np.frombuffer(proc.stdout, dtype=np.float32)
    model = WhisperModel(model_size, device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 8)
    segments, info = model.transcribe(audio, language="ar", word_timestamps=True)
    words = []
    for seg in segments:
        print(f"[{seg.start:5.2f} -> {seg.end:5.2f}] {seg.text.strip()}")
        if seg.words:
            for w in seg.words:
                words.append({"word": w.word.strip(), "start": round(w.start, 2), "end": round(w.end, 2)})

    out_json.write_text(
        json.dumps({"duration": round(info.duration, 2), "scene_breaks": sb_times, "words": words}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Saved {len(words)} word timestamps to {out_json}")


def main():
    ap = argparse.ArgumentParser(description="Generate 1.0x Arabic TTS and word-level timestamps.")
    ap.add_argument("--ep-dir", required=True, help="Episode directory")
    ap.add_argument("--scenes", required=True, help="Path to scenes.json")
    ap.add_argument("--voice", default="Charon", help="Gemini TTS voice name (default: Charon)")
    ap.add_argument("--whisper-model", default="small", help="faster-whisper model size (default: small)")
    ap.add_argument("--skip-tts", action="store_true", help="Reuse existing assets/audio/vo_raw.wav")
    args = ap.parse_args()

    ep_dir = pathlib.Path(args.ep_dir)
    audio_dir = ep_dir / "assets" / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    raw_wav = audio_dir / "vo_raw.wav"
    trimmed_wav = audio_dir / "vo_trimmed.wav"
    norm_wav = audio_dir / "vo.wav"
    out_json = ep_dir / "timings_words.json"

    scenes = json.loads(pathlib.Path(args.scenes).read_text(encoding="utf-8"))
    full_text = "\n\n<short pause>\n\n".join(s["text"] for s in scenes)

    if not args.skip_tts:
        used_model = "gemini-3.8-flash-tts"
        try:
            print(f"Calling {used_model} ({args.voice})...", flush=True)
            wav_bytes = call_gemini_tts(used_model, full_text, voice=args.voice)
        except urllib.error.HTTPError as e:
            print(f"HTTP {e.code} from {used_model}, falling back to gemini-3.8-flash-lite-tts", flush=True)
            used_model = "gemini-3.8-flash-lite-tts"
            wav_bytes = call_gemini_tts(used_model, full_text, voice=args.voice)
        raw_wav.write_bytes(wav_bytes)
        print(f"Saved raw WAV ({len(wav_bytes)} bytes) using {used_model}")

    sb_times = trim_excess_silences(raw_wav, trimmed_wav, num_scene_breaks=max(1, len(scenes) - 1))

    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(trimmed_wav),
            "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
            "-ar", "48000", "-ac", "2",
            str(norm_wav),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    with wave.open(str(norm_wav), "rb") as wf:
        dur = wf.getnframes() / float(wf.getframerate())
    print(f"Normalized 1.0x VO duration: {dur:.2f}s | Scene breaks: {sb_times}")
    if dur >= 59.5:
        print("WARNING: Audio is >= 59.5s! Shorten script or split into Part 1 & Part 2.")

    run_whisper_sync(norm_wav, out_json, sb_times, model_size=args.whisper_model)


if __name__ == "__main__":
    main()
