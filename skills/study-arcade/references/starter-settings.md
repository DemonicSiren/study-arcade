# Starter settings

Default look for every new arcade: Midnight theme, 💊 drugs shown as Both (class + generic name), term highlights on (dotted underline) for all categories, colorblind off, text size A (17 px), no saved custom themes.

Default settings code (paste into ⚙️ Settings → ☁️ Sync & carry over → 📥 Paste a settings code):

```
STUDYARCADE-eyJobCI6dHJ1ZSwib2ZmIjpbXSwic3R5bGUiOiJsaW5lIiwiaGlkZSI6ZmFsc2UsInRoZW1lIjoibWlkbmlnaHQiLCJjYiI6ZmFsc2UsInNpemUiOjE3LCJtaW5lIjpbXSwicngiOiJib3RoIn0=
```

If the student gives you their own `STUDYARCADE-…` code, decode it (base64 → JSON; keys hl, off, style, hide, theme, cb, size, mine, rx, tools) and use it as the defaults (`def` object in settings_ext.py) of every new arcade, including their saved custom themes (`mine:[{n,acc,bg,card,ink}]`) and Learning Tools (`tools:{...}`). The build kit does this automatically when the code is in the profile's `look.settings_code`. Synced account data still wins once it loads.

Themes available: dark = midnight, ocean, forest, sunset, candy, lavender, mint, cherry, coffee, neon, slate, gold, galaxy, mono (high contrast); light = l-paper, l-blush, l-sage, l-sky, l-lilac, l-peach.
