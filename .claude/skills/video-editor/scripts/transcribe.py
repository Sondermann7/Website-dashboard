#!/usr/bin/env python3
"""Transcribe a take to word-level timestamps.

usage: transcribe.py <video-or-audio> <out_words.json> [--model small.en] [--language en]

Output: [{"id":"w0","text":"Hello","start":0.00,"end":0.42}, ...]
Needs: pip install faster-whisper   (model downloads from huggingface.co on first run)
"""
import argparse, json, subprocess, sys, tempfile, os
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")  # plain HTTPS download, fewer hosts needed

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--model", default="small.en")
    ap.add_argument("--language", default=None)
    a = ap.parse_args()
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("faster-whisper missing: pip install faster-whisper")
    wav = tempfile.mktemp(suffix=".wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.src, "-vn", "-ac", "1",
                    "-ar", "16000", wav], check=True)
    model = WhisperModel(a.model, device="cpu", compute_type="int8")
    # decode ourselves (avoids PyAV version mismatches inside faster-whisper)
    import wave, numpy as np
    with wave.open(wav, "rb") as wf:
        audio = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    segs, _ = model.transcribe(audio, word_timestamps=True, language=a.language,
                               vad_filter=True, condition_on_previous_text=False)
    words = []
    for s in segs:
        for w in s.words or []:
            t = w.word.strip()
            if t:
                words.append({"id": f"w{len(words)}", "text": t,
                              "start": round(w.start, 3), "end": round(w.end, 3)})
    os.remove(wav)
    with open(a.out, "w") as f:
        json.dump(words, f, indent=0)
    print(f"{len(words)} words -> {a.out}")
    print(" ".join(w["text"] for w in words))

if __name__ == "__main__":
    main()
