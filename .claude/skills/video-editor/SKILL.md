---
name: video-editor
description: Edit raw video takes into finished vertical social videos (Reels, Shorts, TikTok) - cut dead air, word-snapped captions, hook banner, b-roll, keyword cards, music, end card - and learn any editing style from a reference video. Use when the user gives a raw take, a Drive link to footage, or a reference video and says "edit this", "make a reel", "cut this video", "learn this editing style", "add captions", or gives feedback on a previous edit.
---

# Video editor

A local editor: ffmpeg does the cutting, a transcript decides where, one `edit.json` holds every decision, and a growth log makes the next edit better than the last. No cloud render, no sign-in.

`<SKILL>` below is this folder. Projects live in `video/projects/<slug>/` at the repo root, the growth log in `video/growth/`.

## Before any edit

1. Read `video/growth/rules.md`. Those are approved rules; they override the style file. Skim the last entries of `video/growth/lessons.md` for candidates that are not rules yet.
2. Check tools once per machine: `ffmpeg -version`, `python3 -c "import PIL, faster_whisper"`. Missing: `pip install pillow faster-whisper`. The first transcription downloads a speech model from `huggingface.co` (served from `us.aws.cdn.hf.co`); in a cloud session both hosts must be allowed.
3. Get the footage into `video/projects/<slug>/raw/`. A Drive link works only if the file is shared "Anyone with the link": `curl -L -o raw/take.mp4 "https://drive.usercontent.google.com/download?id=<FILE_ID>&export=download&confirm=t"`. Confirm with `ffprobe` that it is a video, not an HTML sign-in page.

## The loop

Run from `video/projects/<slug>/`.

```bash
python3 <SKILL>/scripts/transcribe.py raw/take.mp4 words.json --model small.en
python3 <SKILL>/scripts/autocut.py raw/take.mp4 words.json edit.json --style talking-head-explainer
# ... make the editorial decisions in edit.json (next section) ...
python3 <SKILL>/scripts/render.py edit.json out/draft.mp4 --draft     # fast, half-res
python3 <SKILL>/scripts/inspect.py out/draft.mp4 out/qa --fps 0.5     # then LOOK at the sheets
python3 <SKILL>/scripts/render.py edit.json out/review.mp4            # 1080x1920 review MP4
```

Never deliver a render whose contact sheets you have not opened. Give the user the review MP4 as a file, with the list of decisions you made and anything marked as inference.

## Editorial decisions (yours, not the script's)

`autocut.py` only removes dead air and filler words. Read the transcript it prints and do the rest in `edit.json` (schema: `references/edit-file.md`):

1. **Retakes.** `review` lists possible false starts as inference. Read each; when the speaker restarts a sentence, delete the first attempt by ending one segment at the last good word and starting the next at the restart. Cut on word boundaries from `words.json` (`start - 0.06`, `end + 0.12`).
2. **Hook.** The first sentence must be the strongest claim in the take. If a better line sits later, reorder is not supported; trim everything before the hook instead. Write `hook.text`: two lines, about 4 words each, a promise or a number, not the topic name.
3. **B-roll.** One visual per talking point, 3-9 s each, anchored to words (`from_word`/`to_word`) so it survives re-cuts. Do not cover the first 8 s (face builds trust) or the CTA.
4. **Cards.** A one-word keyword card on the comment CTA ("Comment ROOF").
5. **Captions.** Fix mis-heard words with `captions.overrides` (brand names, places, product names are the usual misses).
6. **End card.** Handle plus the CTA line.
7. **Length.** Target what the style file observed unless a rule says otherwise. Cut whole sentences that repeat a point before trimming words.

State in your reply which decisions were inference (a guess about what the user wants) versus instruction.

## Learning a new editing style

When the user gives a reference video ("make mine like this"), read `references/style-learning.md`. Output is a new `styles/<name>.json`, never an overwrite of an existing one. Copy the structure and pacing, never the creator's handle, face, wording or branding.

`styles/talking-head-explainer.json` was learned this way; its `observed` block records what was seen.

## B-roll sources

Screenshots, screen recordings, job-site photos and clips drop into `broll/` and work directly. For motion graphics (animated stat cards, lower thirds, title animations) and for cloning a motion you like, read `references/broll.md` (HyperFrames and reanimate, pinned).

## Growth system

After every review round, before replying:

1. Append to `video/growth/decisions.md`: date, project, what you decided, what the user said about it (their words), what changed.
2. If a note would apply to future videos, add it to `video/growth/lessons.md` as a candidate with proof: the user's quote, the project, and the before/after. Label your own interpretation as yours.
3. A lesson becomes a rule in `video/growth/rules.md` only after the user approves that exact rule. Ask once, in one line. Never promote on your own, and never promote from performance numbers alone without asking.
4. Reuse before building: check `styles/` and the b-roll blocks in `video/blocks/` before making a new one.

## Limits (say so rather than fake it)

- The speaker-in-corner b-roll layout is a rounded box, not a background cut-out.
- No reordering of segments, no multi-camera, no speed ramps, no word-by-word caption highlight.
- HDR phone footage is tone-mapped automatically; that path is untested, so check skin tones on the first frame sheet.
- Landscape footage is centre-cropped to vertical; if the speaker is off-centre, say so and ask.
