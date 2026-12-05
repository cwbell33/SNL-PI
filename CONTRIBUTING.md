# Contributing

## Post to the internal library

1. Search first, then create from a template with `python tools/snl.py new`.
2. Fill it in. Every contribution needs a mission priority and at least one source row.
3. Read and clean it yourself. Put your handle in `human_cleaned_by` and in `Opened by` for sources you opened.
4. Run `python tools/snl.py index` and `python tools/snl.py check`, push a branch and open a pull request.

## Promote

1. `python tools/snl.py promote library/<type>/<slug>`
2. Complete `methodology.md` and list `datasets`.
3. A subject reviewer (domain reviewer or higher, in that priority) and a different skeptic (trusted or higher) each complete a file in `reviews/`. Authors cannot review.
4. All nine tenets must pass.

## Publish

1. An editor who is not the main author runs `python tools/snl.py publish <slug> --editor <handle>`.
2. Rewrite as a brief of about two pages. Re-verify numbers and sources.
3. A release approver (editor or maintainer) adds their handle in their own commit.

`publications/` is still inside the private repository. Copy releases to a public site or repo only after approval.
