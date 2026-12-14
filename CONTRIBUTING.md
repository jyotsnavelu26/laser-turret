# How we work

```
issue -> branch -> code -> test -> safety check -> PR -> review -> merge
```

1. Every piece of work gets a GitHub issue. Assign yourself so we don't both do the same thing.
2. Start from the latest main:
   ```
   git checkout main && git pull
   git checkout -b vision/blinds-detection
   ```
   Prefixes: `vision/`, `firmware/`, `hardware/`, `dataset/`, `docs/`.
3. Write the code. Claude Code slash commands for each step are in `claude/commands/`:
   - `/start-task` - plan before coding
   - `/test` - run and read the tests
   - `/safety-check` - check the diff against the laser rules
   - `/handoff` - update notes and open the PR
4. Open a PR (`gh pr create`). Fill in the template.
5. The other person reviews. CI runs the tests. Anything touching a safety rule needs both of us.
6. Merge, delete the branch, `git pull`.

At the end of a session, update `claude/PROGRESS.md` (or run `/handoff`).

## Who owns what
| Area | Owner | Files |
|---|---|---|
| Vision / tracking | | `vision/`, `tests/` |
| Firmware / hardware | | `firmware/`, `cad/`, `docs/07-*` |
| Dataset / model | | `tools/`, `datasets/`, `docs/06-*` |

## Testing with the laser powered
Only in person, following `docs/04-safety.md`:
- [ ] OD4+ 650 nm goggles on everyone
- [ ] Balloon tied to a stand, matte backstop, no mirrors or windows in the beam path
- [ ] Base fixed to the table
- [ ] Dry run first (`--no-serial`), then key switch on
- [ ] Write down what happened in the issue or PR

## Datasets
Images stay out of git. Share them through a shared drive folder and note which dataset
version and settings were used when you train a model.
