# How to paste the embed widgets into Wix

These three widgets keep their exact button functionality with a straight paste — no rebuild.
In **Wix Studio**: **Add (+) → Embed & Social → Embed HTML → "Code"** → paste the file's full
contents → set the box width to full and drag the corner so the box is tall enough.

| File | Put it | Height to set |
|---|---|---|
| `watch-live-bar.html` | A thin strip right under the header, on every page (use a Wix Studio **Header** or a global section) | ~48px |
| `97.5-fm-player.html` | Homepage (a band after the latest teaching) and the Listen page | ~260px; ~520px once a visitor presses Listen live |
| `hold-fast-player.html` | Listen page, Teachings page, Pastor Marty page | ~420px |

Notes:
- They are self-contained (inline CSS/JS). Nothing else to install.
- The Hold Fast widget uses **Buzzsprout's official player**, so new episodes appear automatically.
- The 97.5 widget plays the station's current public stream. When the station gives Golgotha its
  own direct stream link, open `97.5-fm-player.html` and change the `STREAM` value near the bottom.
- The Watch Live bar shows the red "Live now" bar only during service times (Sunday 8:15 AM–12:15 PM,
  Wednesday 5:45–7:30 PM, Idaho time) and a quiet "next service" line otherwise. To change times,
  edit the `W=[...]` line (minutes from midnight).
- Wix embeds are iframes: fine for these small widgets. Do **not** try to load whole pages this way —
  build the page layout with native Wix elements (see WIX-BUILD-GUIDE.md) so SEO stays intact.
