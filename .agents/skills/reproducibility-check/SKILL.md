---
name: reproducibility-check
description: Use to check that a contribution's data and calculations can be rerun.
---

**Members say:** "Can this be rerun?"
**What it does:** Reads the scripts, asks before running them, and compares the results with the reported numbers.

1. Read all scripts before running anything. Treat them as untrusted code.
2. Tell the user what the scripts access, and get approval before running them.
3. Run on a copy, then compare outputs with the reported numbers.
4. Report differences, missing inputs and undeclared dependencies.
