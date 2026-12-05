# Handoff to Claude Code

Starter built 2026-12-04 from the whitepaper outline: https://claude.ai/code/artifact/f5cc9777-8b9c-46c3-9e48-fe655a6dbb5f

## Before you start

The `.claude/` and `.github/` folders were extracted into this folder on 2026-12-04.

## First prompt to paste

> Read AGENTS.md, README.md and HANDOFF.md. Run the tests and `python tools/snl.py check`. Then run `git init` on a `main` branch and make the first commit. Do not create a remote or push until I confirm the repository name and that it is private.

## Next tasks

- [x] Create a private GitHub repository: https://github.com/cwbell33/SNL-PI, pushed 2026-12-04
- [ ] Finish Stage 1 of `governance/github-setup.md`: in Settings > Actions, allow only actions made by GitHub
- [ ] Pay for Pro or Team and protect `main` (Stage 2) before inviting members
- [ ] Add real members, levels and topics to `governance/contributors.json` (members run `python tools/snl.py join`)
- [ ] Write the pilot question (an active debate bearing on the mission). Draft on branch `question/mha-accelerator-net-housing`; content paused
- [ ] Have two members try the setup from scratch and note where they get stuck. A first dry run on 2026-12-04 led to `doctor`, `join` and the step-by-step README
- [ ] Link checker for source URLs (report only)
- [ ] Discord onboarding: sign-up form, contributor terms, then repository invite
- [ ] Design system for briefs, charts and maps
- [ ] Choose licenses for text, code and data

## Decisions still open

Name, release approver, how expertise is verified, non-local access, licensing, hosting cost.
