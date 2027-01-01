# Local visual assets

These are AI-generated illustrative images, not photographs of a named real club,
player or stadium. The aerial stadium composition was inspired by the reference
image supplied with the design request. The images are served locally; the match
renderer also includes a procedural fallback if the stadium image cannot load.

- `stadium-aerial.jpg`: night-time stadium backdrop and match/league section headers.
- `stadium-epic.jpg`: dramatic floodlit arena artwork for the "ورزشگاه من" section header.
- `training-ground.jpg`: training, squad, formation and dugout artwork.
- `club-trophy.jpg`: career, transfers and club facilities artwork.
- `manager-portrait.png`: illustrated manager avatar (career card + topbar coach chip).
- `market-lens.png`: golden scouting magnifier badge for the transfer-market header.
- `transfer-market-bg-v2.jpg`: current transfer-market page backdrop (scouting desk
  with a tactical tablet and the floodlit stadium behind the window). It replaces
  the oversized `transfer-market-bg.jpg`, which is kept only as an unused spare.
- `dashboard-bg.png`: user-supplied floodlit stadium photo (720 × 360). Animated
  backdrop of the next-match card only (`.nextMatch`: slow zoom, light sheen sweep,
  green glow pulse) — see the v16 CSS block. It is deliberately NOT used as the
  whole-dashboard background. Readability of the card text relies on the dark
  scrims layered over this image; keep them if you retune the styles.

The stadium backdrop is 1600 × 1000 pixels. Its unmarked grass rectangle is covered
by the Canvas pitch at x=240, y=170, width=1120, height=660. Physics remain in
105 × 68 world units, independent of rendering and responsive/zoomed views.
