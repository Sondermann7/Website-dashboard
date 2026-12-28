# Golgotha Fellowship — Wix build package

Everything to rebuild the new design in Wix (Pastor Marty stays on Wix). The code site can't be
imported into Wix, so this is a design handoff: rebuild the layout with native Wix elements, drop
the three interactive pieces in as embeds, and use these exact assets, colors and copy.

**Start here, in order:**
1. `DESIGN-TOKENS.md` — colors, fonts, sizes, radii, shadows (set these in Wix first).
2. `WIX-BUILD-GUIDE.md` — page-by-page build, button targets, redirects.
3. `COPY.md` — all page text (marks the church's verbatim words vs. placeholders for Marty).
4. `embeds/` — three paste-ready widgets + `EMBED-INSTRUCTIONS.md`:
   - `watch-live-bar.html` — time-based "Live now" bar
   - `97.5-fm-player.html` — Listen-live radio player
   - `hold-fast-player.html` — Hold Fast podcast player (auto-updates)
5. `assets/` — every photo (duplicates removed), 5 book covers, logos. See `assets/ASSET-LIST.md`.

**Use Wix Studio**, not the classic editor.

**Two launch blockers to settle with Pastor Marty:** his exact **Statement of Faith** text (beliefs
page) and the exact **Give** page link. Both are noted in the guide.
