# Learning a style from a reference video

Goal: a `styles/<name>.json` that makes the user's footage feel like the reference. Structure and pacing are learnable; the creator's identity is not yours to copy.

## 1. Measure

```bash
python3 <SKILL>/scripts/inspect.py ref.mp4 ref_qa --fps 1          # sheets + cuts + avg shot length
python3 <SKILL>/scripts/transcribe.py ref.mp4 ref_words.json       # pace, script structure
python3 <SKILL>/scripts/inspect.py ref.mp4 ref_qa --at 3 20 60     # full-res frames to read small text
```

Open every sheet. From `ref_words.json` compute words per second and where the sentences break.

## 2. Write down what you see, with timestamps

- **Structure**: what is on screen in each stretch (face, b-roll, card, end card) and what the speaker is doing in the script at that moment (hook, promise, point 1..n, proof, CTA).
- **Hook**: banner or not, lines, how long it stays, where it sits.
- **Captions**: words per chunk, case, weight, colour, outline or box, vertical position, whether it moves when b-roll is up.
- **Cuts**: average shot length, framing changes on cuts, dead air or none.
- **B-roll**: kind, seconds each, how the speaker stays present, first b-roll timestamp.
- **CTA and end**: keyword card, end card length, what is shown.
- **Audio**: music or none, how loud under the voice (from the user if you cannot tell).

## 3. Map to a style file

Copy `styles/talking-head-explainer.json`, rename, and change only what you measured. Put the measurements in `observed` so the next editor can see the evidence. Positions are fractions of the frame; sizes are pixels at 1080 wide.

Anything the renderer cannot do (see Limits in SKILL.md) goes in `observed.not_reproduced` with the closest substitute you chose. Tell the user; do not silently approximate.

## 4. Prove it

Render 15-20 s of the user's footage in the new style, put a frame of it next to the reference frame at the same structural moment, and show both. The style is learned when the user says so, not before.
