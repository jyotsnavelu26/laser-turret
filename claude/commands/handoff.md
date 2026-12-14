---
description: Wrap up a session and open the PR
---
1. Run `python tests/test_detection.py`. Stop if it fails.
2. Update `claude/PROGRESS.md` as `claude/CLAUDE.md` describes: in progress, next, open questions.
3. Commit (`area: what changed`).
4. Push and open a PR with `gh pr create` using the template. Include the test output and safety check result. Ask before pushing.
