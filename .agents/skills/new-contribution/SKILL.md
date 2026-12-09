---
name: new-contribution
description: Use when a member wants to add a question, dataset, analysis, visualization or map to the institute repository.
---

**Members say:** "Start a new question about bus lane speeds."
**What it does:** Looks for existing work first, then creates the page from a template for you to fill in.

1. Run `python tools/snl.py search <words>` first. If related work exists, show it and ask whether to extend it.
2. Ask for the owner's handle (their GitHub username) and the mission priority if unknown. If the owner is not in `governance/contributors.json`, run `python tools/snl.py join --handle <handle> --name "<name>"` with the name they want shown. Never ask for contact details: the repository is public.
3. Ask for a plain-words title, then run `python tools/snl.py new <type> <slug> --owner <handle> --priority <key> --title "<title>"`. The title is the one field that can't stay `TODO`.
4. Fill the template from real material only. Leave `TODO` where evidence is missing. Any data you download or transcribe becomes its own dataset entry: follow the `add-dataset` skill, and link to it from the contribution.
5. Leave `human_cleaned_by` and the `Opened by` column as `TODO`. Only the person fills them.
6. Run `python tools/snl.py index` and `python tools/snl.py check`. Fix everything under "things to fix"; the "Not yet reviewed" items are the owner's list. Show it to them: it can merge before they finish it.
