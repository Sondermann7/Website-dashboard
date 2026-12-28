# Golgotha Fellowship — Wix build guide

How to rebuild the new design in **Wix** so it matches, keeps the working buttons, and stays
SEO-clean. The code site can't be imported into Wix (closed platform), so the layout is rebuilt
with native Wix elements and the three interactive pieces drop in as embeds.

**Use Wix Studio** (the modern editor), not the classic Wix Editor — it does responsive layout
and global sections properly. Start from a blank site.

## 0. Before you build
1. Set the brand colors and fonts once (see `DESIGN-TOKENS.md`). Add **Source Serif 4** and
   **Source Sans 3** from Wix's Google Fonts list.
2. Upload every image from `assets/` to Wix Media. Names and uses are in `assets/ASSET-LIST.md`.
3. Keep the page background **warm paper `#fbfaf7`**, not pure white.

## 1. Global header (every page)
- Left: Golgotha logo (`assets/logos/golgotha-logo-navy.svg`). Right: nav + a **Give** outline
  button + a **Plan Your Visit** filled navy button.
- Nav: I'm New · About · Teachings · Ministries · Events. Utility row (small, above): 97.5 FM Live ·
  Watch Live · Location · Prayer · Contact · phone 208-572-3317.
- Directly under the header, on every page: the **Watch Live bar** embed (`embeds/watch-live-bar.html`).

## 2. Homepage (top to bottom)
1. **Hero** — full-bleed photo `assets/photos/welcome.jpg` with a dark navy gradient. Eyebrow
   "Downtown Nampa, Idaho", big serif headline "You're welcome *here.*", one sub-line, two buttons
   (Plan Your Visit, Watch a Teaching). On mobile: photo on top filling the screen, text over the
   bottom. A white **Service times** card sits to the right (desktop) / below (mobile): Sundays
   8:30 & 10:30 AM, Wednesdays 6:00 PM, address, Get directions button, and three chips
   (Casual dress · Kids through 6th grade · Greeters to help).
2. **Welcome** — photo `community.jpg` left, text right. Use the VERBATIM welcome wording (COPY.md).
3. **A Sunday here** — 3 steps with photos (`sunday-teaching`, `sunday-fellowship`, `kids`): "We open
   the Bible", "No dress code, no pressure", "Your kids are cared for".
4. **Latest teaching** — navy panel. Embed the latest YouTube sermon (Wix YouTube element), title +
   date beside it, buttons: Watch now, All teachings.
5. **97.5 FM band** — the `97.5-fm-player.html` embed, full width.
6. **Ministries** — photo tiles linking to each ministry (kids, youth, men, women, outreach, missions).
7. **Life at Golgotha** — a row of gallery photos (`gallery-2…9`).
8. **"Hold fast." + beliefs** — navy panel, big "Hold fast." headline, Hebrews 10:23–25, and
   "Anchored in Scripture. Centered on *Jesus Christ.*" with Read what we believe / Our mission.
9. **Events** — 3 upcoming events (or a line if none), link to full schedule.
10. **Find us** — a Wix Google Maps element pinned to 1404 1st Street South, Nampa ID 83651, with the
    address, service times, Get directions.
11. **Prayer / connect** — "Have a question, or need prayer?" with Request prayer / Contact / Call.
12. **Footer** — logo + "a gathering of believers in Jesus Christ…", service times, address, phone,
    email, and three link columns (Visit / About / Grow). Social: YouTube, Facebook, Instagram.

## 3. The other pages
Each page is a photo header (eyebrow + serif title + one intro line — all text in `COPY.md`,
photo in `ASSET-LIST.md`) then the content below.
- **I'm New** — welcome, service times, map, an FAQ ("Your questions, answered"), a "let us know you're coming" note.
- **About** — who we are, Acts 2:42 rhythm, Calvary Chapel identity (verbatim), mission *(placeholder)*.
- **Pastor Marty** — portrait, bio *(placeholder)*, ministry timeline, his 5 books (covers in
  `assets/book-covers/`, link each to its Amazon/Audible page), the Hold Fast player embed.
- **Teachings** — latest sermon, link to the YouTube channel archive, the Hold Fast player embed,
  the 97.5 FM band.
- **97.5 FM & Hold Fast (Listen)** — 97.5 band at top, Hold Fast player, radio times.
- **Watch Live** — "we're live / next service" card, weekly times, how-to-watch steps, 97.5 card.
- **Ministries** (hub + one page each: kids, youth, men, women, outreach, missions).
- **Events**, **Location** (map), **Prayer** (Wix Form), **Contact** (Wix Form + map), **Give**,
  **Beliefs**, **Leadership**, **Get Involved**.

## 4. Buttons & links (where each goes)
- Plan Your Visit → I'm New · Watch a Teaching / Watch now → Teachings (or YouTube) · Watch Live bar →
  `youtube.com/@Golgothafellowship/live` · Give → the church's ChMeetings giving page
  (`golgotha.chmeetings.com`, confirm exact Give URL) · Get directions → Google Maps to the address ·
  Listen live → handled inside the 97.5 embed · Call → `tel:208-572-3317` · Prayer/Contact → Wix Forms.
- Keep the old site's URLs or set 301 redirects in Wix (e.g. /what-we-believe → /beliefs).

## 5. Redirects to set in Wix (SEO)
`/what-we-believe → /beliefs` · `/feed-my-lambs → /ministries/kids` and any other old Wix paths.
Keep page titles and descriptions from `COPY.md`; don't let Wix auto-title them.

## 6. Features that change on Wix (be honest with Marty)
- **Automatic sermon pages / feeds**: the code site built an SEO page per sermon and pulled new
  YouTube + podcast items automatically. Wix won't do that for free — the Hold Fast player
  auto-updates, but per-sermon SEO pages become manual (or a paid Wix app). 
- Everything else (design, buttons, players, map, forms, giving) rebuilds cleanly in Wix Studio.
