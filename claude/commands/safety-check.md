---
description: Check changes against the laser safety rules
---
Look at `git diff main...HEAD` plus uncommitted changes, against the safety rules in claude/AGENTS.md and docs/04-safety.md.

For each rule, say: kept, weakened, or not touched.
- laser off with a person in view / hand too close / too dark / searching / aimed too low
- `TOO_DARK_V` not lowered, `COUNTDOWN_S` >= 3
- starts disarmed, `q` turns it off
- firmware: 0.5 s serial timeout, >20° down cut-off, 10 s firing limit

End with "No safety rules affected" or a list of what needs both of us to approve.
