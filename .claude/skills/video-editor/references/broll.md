# B-roll

## What works directly

Drop files in the project's `broll/` and reference them from `edit.json`:

- Screenshots and photos (png, jpg, webp): job-site photos, estimates, reviews, maps.
- Clips (mp4, mov): drone, install footage, screen recordings. Audio is dropped.

Portrait media fills the frame; landscape media sits in the top half above the speaker box. One visual per talking point, 3-9 s.

Reusable pieces (logo sting, a stat card you will use again) go in `video/blocks/` with a one-line note in `video/blocks/README.md` saying what each is for. Check there first.

## Motion graphics: HyperFrames (optional)

HyperFrames renders HTML/CSS/GSAP to MP4 frame by frame. Use it for animated stat cards, lower thirds, title animations, charts. Its output is a normal MP4 you place as b-roll.

- Repo: https://github.com/heygen-com/hyperframes - pinned commit `173a698b8597dd75c14f7e8b98516b54a33b42af`, npm `hyperframes@0.10.42`.
- Its own skills (`skills/hyperframes/SKILL.md` in the repo) are the instructions; read them before writing a composition. Local render only: no HeyGen sign-in, no cloud render.
- Its CLI sends a usage note to HeyGen unless told not to. Tell the user once before the first run and respect a no.
- Render blocks at 1080x1920 for `full` / `pip`, or 1080x1080 for `card`.
- Status: NOT yet run in this repo's environment. Treat the first use as a setup task and report what worked.

## Cloning a motion you like: reanimate (optional)

reanimate records an animation (live site, screen recording, mp4, gif, Lottie), rebuilds it in code, then measures the copy against the original frame by frame until they match.

- Repo: https://github.com/NiazMorshed2007/reanimate - pinned commit `3f7a55a2986a84ca2173e86ee9127eefe31d046d`. Needs Bun 1.1+ and Playwright Chromium.
- Use: point it at the motion ("the caption pop at 0:03-0:05 of ref.mp4"), have it rebuild as HTML/GSAP, then render that through HyperFrames into `video/blocks/`.
- It matches motion (timing, easing, distance), not the look. Put the brand's look on top.
- Status: NOT yet run in this repo's environment.

Bump either pin only on purpose, and note the new commit here.
