---
name: new-contribution
description: Use when a member wants to add a question, dataset, analysis, visualization or map to the institute repository.
---

1. Run `python tools/snl.py search <words>` first. If related work exists, show it and ask whether to extend it.
2. Ask for the owner's handle and the mission priority if unknown.
3. Run `python tools/snl.py new <type> <slug> --owner <handle> --priority <key>`.
4. Fill the template from real material only. Leave `TODO` where evidence is missing.
5. Leave `human_cleaned_by` and the `Opened by` column as `TODO`. Only the person fills them.
6. Run `python tools/snl.py index` and `python tools/snl.py check`, then list what the owner still has to do.
