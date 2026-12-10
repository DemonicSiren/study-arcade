# ⌚ watch-content.json format

The file the watch app, the Shortcuts in [shortcuts.md](shortcuts.md) and the arcade's misses import box share. A made-up example is in [`examples/sample-watch.json`](../../examples/sample-watch.json).

**Keep real files private.** They hold course material, often including teacher questions. `watch-content*.json` is gitignored. Store yours in iCloud Drive or on your phone, not in a public repo.

```jsonc
{
  "version": 1,
  "source": "My Final Study Arcade",
  "flashcards":   [{ "id", "system", "front", "back", "arcadeKey" }],
  "popQuiz":      [{ "id", "system", "question", "choices": [..], "correctIndex", "why", "teacher", "arcadeKey" }],
  "priority":     [ /* same shape as popQuiz; may be long */ ],
  "acronyms":     [{ "id", "term", "meaning" }],
  "labDrill":     [{ "name", "low", "high", "unit", "note" }],
  "questionBank": [ /* same shape as popQuiz; the full pool */ ]
}
```

| List | Used for |
|---|---|
| `popQuiz` | Short questions for notifications (watch app, Shortcuts). Falls back to `questionBank`. |
| `questionBank` | ❓ Quiz rounds. Falls back to `popQuiz`. |
| `priority` | 🚨 Priority flash, one at a time. |
| `flashcards` | 🃏 Flashcards. |
| `acronyms` | 🔤 Acronym of the day (same one all day). |
| `labDrill` | 🧪 Lab drill. A random value low, normal or high; decimals follow the range (7.35 → two places). |

Rules:
- `correctIndex` points at the right choice. Every app shuffles choices before showing them.
- `system` is the unit name shown in ⚙️ Settings › Systems. Use the same text the arcade uses, emoji included.
- `arcadeKey` is how a miss finds its way back into the arcade:
  - **questions:** the question text with HTML removed, first 140 characters (the arcade's `qkey`);
  - **flashcards:** `<unit id>|<front text, first 90 characters>` (the spaced-flashcards key).
- Every list is optional. Missing lists just hide that mode.

The 📤 misses export is one `arcadeKey` per line. Paste it into the arcade at 🎯 Game Plan › ⌚ Study on your watch › 📥 Bring in misses from the watch.
