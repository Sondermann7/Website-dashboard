# edit.json

One file per project. Every path is relative to the file. Times under `segments` are SOURCE seconds; every other time is OUTPUT seconds (after cuts). Prefer word ids over seconds: they survive re-cuts. `render.py` writes `<out>.timeline.json` with every kept word and caption in output time.

```json
{
  "source": "raw/take.mp4",
  "words": "words.json",
  "style": "talking-head-explainer",
  "style_overrides": { "captions": { "size": 60 } },

  "segments": [
    { "start": 0.42, "end": 6.10, "zoom": 1.0 },
    { "start": 7.95, "end": 14.30, "zoom": 1.08 }
  ],

  "hook": { "text": "3 signs your roof\nwon't survive winter", "start": 0, "end": 9 },

  "broll": [
    { "src": "broll/hail-damage.jpg", "from_word": "w42", "to_word": "w58", "layout": "pip" },
    { "src": "broll/drone.mp4", "start": 21.0, "end": 26.5, "layout": "full", "src_start": 3 },
    { "src": "broll/estimate.png", "from_word": "w90", "to_word": "w101", "layout": "card" }
  ],

  "cards": [ { "text": "ROOF", "from_word": "w230", "to_word": "w236" } ],

  "captions": { "enabled": true, "overrides": { "w12": "Bartlett" }, "hide": ["w77"] },

  "music": { "src": "music/bed.mp3", "gain_db": -24 },
  "watermark": "@handle",
  "end_card": { "handle": "@handle", "line": "Comment ROOF", "seconds": 3.5, "hold": true }
}
```

## Fields

| Field | Meaning |
| --- | --- |
| `segments` | Kept ranges of the source, in source order, no overlap. `zoom` is the punch-in for that range; alternating 1.0 / 1.08 hides jump cuts. Same zoom on both sides of a cut = visible jump. |
| `hook` | Banner pinned at the top. `\n` splits lines; each line gets its own rounded box. Empty text = no banner. |
| `broll[].layout` | `pip`: b-roll takes the frame, speaker in a rounded box bottom-right, captions move up. `full`: b-roll only, voice continues. `card`: b-roll as a rounded card at the top, speaker stays full frame. |
| `broll[].fit` | `cover` fills and crops, `contain` shows all of it. Default: `full` covers; `pip` covers portrait media and contains landscape; `card` contains. |
| `broll[].src_start` | Seconds into a b-roll video to start from. Videos loop if shorter than the window; images get a slow drift. B-roll audio is never used. |
| `cards` | Big keyword card at the top (comment CTA). `style` on a card overrides `card` style keys. |
| `captions.overrides` | Word id -> corrected text. Empty string removes the word. |
| `captions.hide` | Word ids with no caption (keeps the audio). |
| `music` | Looped to length, ducked under the voice, faded out. |
| `end_card` | `hold: true` (default) freezes the last frame for `seconds`, dims it, centres `line` and `handle`. `hold: false` dims the last `seconds` of speech instead. |
| `style_overrides` | Deep-merged over the style file for this project only. |
| `review`, `auto` | Written by `autocut.py` for the editor; ignored by the renderer. |

## Errors worth knowing

- `word wNN is not in the cut`: a b-roll or card anchors to a word you removed. Re-anchor it.
- `segment N overlaps`: segments must be in source order.
- A draft that looks right but has a visible jump at a cut: both sides have the same `zoom`.
