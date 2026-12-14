---
description: Wrap up a session and open the PR
---
1. Run `.venv/bin/python tests/test_detection.py`. Stop if it fails.
2. Go through `prompts/safety-check.md`.
3. Update "Where we left off" in AGENTS.md: done, next, open questions.
4. Commit (`area: what changed`).
5. Push and open a PR with `gh pr create` using the template. Include the test output and safety check result. Ask before pushing.
