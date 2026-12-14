---
description: Plan a task before writing code
---
Task: $ARGUMENTS

1. If it's an issue number, read it with `gh issue view`.
2. Check we're on a feature branch, not `main`. If not, suggest a name and create it.
3. Read the files involved and the rules in claude/AGENTS.md.
4. Short plan: files to change, new settings for `vision/config.py`, new checks for `tests/test_detection.py`.
5. Say if it touches a safety rule or file. Wait for an OK before editing.
