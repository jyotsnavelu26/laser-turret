# Claude notes

Project rules, layout and commands are in `claude/AGENTS.md` (imported below), so there is only one copy to keep up to date.

@AGENTS.md

## Where files go
- Any file that only Claude reads goes in this `claude/` folder (rules, progress, commands,
  notes). Two exceptions have to stay in the top folder so Claude Code finds them: the
  one-line `CLAUDE.md`, and `.claude/commands`, a link to `claude/commands/`.
- Slash commands (`/start-task`, `/test`, `/safety-check`, `/handoff`) live in
  `claude/commands/`. Add new ones there.
- Files people read (docs, README, code) stay where they are.

## How Claude works in this repo
- Never work on `main`. Use a feature branch named as in `CONTRIBUTING.md`
  (`vision/...`, `firmware/...`, `hardware/...`, `dataset/...`, `docs/...`).
- Before editing a safety file (`vision/tracker.py`, `vision/people.py`, `vision/lighting.py`,
  `vision/config.py`, `firmware/`), stop and ask. Both team members have to approve safety changes.
- Before a commit or PR, run the `/safety-check` steps and the checklist in
  `.github/pull_request_template.md`.
- Run `python tests/test_detection.py` and show the result before saying a change works.

## Progress (resume after an interruption)
- Start of a session: read `claude/PROGRESS.md` and `git log --oneline -5`. Nothing else.
- Update `PROGRESS.md` only after finishing a step, after a commit, or before stopping.
  Don't update it after every edit.
- Overwrite it, never append. Keep it under 15 lines: what's in progress, what's next,
  and anything not obvious from the code (decisions, blockers, half-finished work).
- Git history is the log. Don't repeat in `PROGRESS.md` what commits already say.
