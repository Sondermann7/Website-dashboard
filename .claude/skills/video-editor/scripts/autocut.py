#!/usr/bin/env python3
"""First-pass cut: words.json -> edit.json (the one edit file).

usage: autocut.py <source.mp4> <words.json> <edit.json> [--style talking-head-explainer]
                  [--max-gap 0.45] [--keep-fillers]

Removes dead air between words and filler words, snaps every cut to a word
boundary, alternates punch-in zoom across cuts. It does NOT judge content:
possible retakes are listed under "review" as inference for the editor to decide.
"""
import argparse, json, os, re, subprocess

FILLERS = {"um", "uh", "umm", "uhh", "erm", "hmm", "uhm"}
HERE = os.path.dirname(os.path.abspath(__file__))


def norm(t):
    return re.sub(r"[^a-z0-9']", "", t.lower())


def load_style(name):
    p = name if os.path.exists(name) else os.path.join(HERE, "..", "styles", name + ".json")
    with open(p) as f:
        return json.load(f)


def duration(src):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", src], capture_output=True, text=True).stdout
    return float(out.strip())


def find_retakes(words):
    """Flag a phrase start that is said again within the next ~14 words (false start)."""
    toks = [norm(w["text"]) for w in words]
    flags = []
    i = 0
    while i < len(toks) - 3:
        tri = toks[i:i + 3]
        if all(tri):
            for j in range(i + 3, min(i + 15, len(toks) - 2)):
                if toks[j:j + 3] == tri:
                    flags.append({"inference": True, "kind": "possible_retake",
                                  "drop_from": words[i]["id"], "drop_to": words[j - 1]["id"],
                                  "text": " ".join(w["text"] for w in words[i:j]),
                                  "said_again_at": words[j]["id"]})
                    i = j - 1
                    break
        i += 1
    return flags


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source"); ap.add_argument("words"); ap.add_argument("edit")
    ap.add_argument("--style", default="talking-head-explainer")
    ap.add_argument("--max-gap", type=float, default=None)
    ap.add_argument("--keep-fillers", action="store_true")
    a = ap.parse_args()

    style = load_style(a.style)
    cut = style.get("cut", {})
    max_gap = a.max_gap if a.max_gap is not None else cut.get("max_gap", 0.45)
    pre, post = cut.get("pad_pre", 0.06), cut.get("pad_post", 0.12)
    zooms = cut.get("zoom_cycle", [1.0, 1.08])

    with open(a.words) as f:
        words = json.load(f)
    dur = duration(a.source)
    kept = [w for w in words if a.keep_fillers or norm(w["text"]) not in FILLERS]
    dropped = [w["id"] for w in words if w not in kept]

    segs, cur = [], None
    for w in kept:
        if cur and w["start"] - cur["last_end"] <= max_gap:
            cur["last_end"] = w["end"]; cur["to_word"] = w["id"]
        else:
            if cur: segs.append(cur)
            cur = {"first_start": w["start"], "last_end": w["end"],
                   "from_word": w["id"], "to_word": w["id"]}
    if cur: segs.append(cur)

    out = []
    for i, s in enumerate(segs):
        start = max(0.0, s["first_start"] - pre)
        end = min(dur, s["last_end"] + post)
        if out and start < out[-1]["end"]:
            start = out[-1]["end"]
        out.append({"start": round(start, 3), "end": round(end, 3),
                    "zoom": zooms[i % len(zooms)],
                    "from_word": s["from_word"], "to_word": s["to_word"]})

    rel = lambda p: os.path.relpath(os.path.abspath(p), os.path.dirname(os.path.abspath(a.edit)))
    edit = {
        "source": rel(a.source),
        "words": rel(a.words),
        "style": a.style,
        "segments": out,
        "hook": {"text": "", "start": 0, "end": style.get("hook", {}).get("seconds", 8)},
        "broll": [],
        "cards": [],
        "captions": {"enabled": True, "overrides": {}},
        "music": None,
        "end_card": None,
        "review": find_retakes(kept),
        "auto": {"dropped_fillers": dropped, "max_gap": max_gap},
    }
    with open(a.edit, "w") as f:
        json.dump(edit, f, indent=2)
    keep = sum(s["end"] - s["start"] for s in out)
    print(f"{a.edit}: {len(out)} segments, {keep:.1f}s kept of {dur:.1f}s "
          f"({100 * (1 - keep / dur):.0f}% removed), {len(dropped)} fillers, "
          f"{len(edit['review'])} possible retakes to review")


if __name__ == "__main__":
    main()
