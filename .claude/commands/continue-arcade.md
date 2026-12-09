---
description: Pick up Study Arcade plugin development where the claude.ai chat left off
argument-hint: "[what to work on next, optional]"
---
You are continuing development of the **study-arcade** Claude plugin in this repo. It was designed and built in a long claude.ai chat; everything from that chat is captured here.

1. Read `CLAUDE.md`, then `docs/HANDOFF.md` and `docs/CHANGELOG.md` (especially "Next up").
2. Install the test dependencies if they're missing, then run `python3 tests/run_tests.py`. Report PASS/FAIL in one line.
3. Give a short status: the current version, what the plugin does (3 bullets), and the top items in "Next up".
4. If arguments were given, treat them as the task: $ARGUMENTS. Otherwise ask the owner which "Next up" item to do first (offer 3 choices).
5. While working:
   - follow the conventions and the privacy rule in `CLAUDE.md`;
   - keep `docs/CHANGELOG.md` updated;
   - rerun the tests before every commit;
   - when you finish a feature, offer to cut a release (bump the version, package `study-arcade.plugin`, tag, GitHub Release).
