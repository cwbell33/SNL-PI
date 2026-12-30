# Get involved

Seven ways to help, from five minutes in a browser to owning a piece of research. Pick one that suits you; you can switch any time. On the website, the [Get involved](https://cwbell33.github.io/SNL-PI/join.html) page lets you fill in a short profile and shows these with a button to start each one.

Everything here is public. Never put an email, phone number or Discord username in the library.

**For AI assistants:** this file is the list of ways a member can help. Each way has a `<!-- way: key -->` marker; the key is what `python tools/snl.py join --ways` stores. Offer the ways that fit the member's profile, then follow the steps and skills named under the one they choose. The rules in `AGENTS.md` still apply: never fill in a sign-off, a check result or a verdict, and never write prose a person will sign without saying it is yours.

## Check facts
<!-- way: fact-check -->

**In short:** Open a source and say whether it really supports the claim.
**Good for:** Anyone. No expertise needed: careful reading is the skill.
**Time:** A few minutes a claim.
**You need:** A free GitHub account and a browser.
**Start here:** [Check a claim](https://cwbell33.github.io/SNL-PI/check.html)
**Ask your assistant:** "Find me a claim to check."
**Starter tasks:** [way: check facts](https://github.com/cwbell33/SNL-PI/labels/way%3A%20check%20facts)

1. The Check claims page shows one claim at a time, with its source.
2. Open the source yourself and find the page, table or number.
3. Answer on the page and tap **Send my check**. GitHub opens with it filled in; tap **Create**. A maintainer reviews it.

Also: open the sources of a project in the [To do](https://cwbell33.github.io/SNL-PI/todo.html) page's "Sources anyone can open" list, and sign them with your username.

## Add data or research
<!-- way: add-sources -->

**In short:** Bring a dataset or an academic study into the library, so others can build on it.
**Good for:** People who know where the numbers are, or who read research: students, analysts, planners, economists.
**Time:** An hour or two for a dataset; less to suggest a study.
**You need:** For a study, a browser. For a dataset, a copy of the library and an AI assistant.
**Start here:** [Suggest a source](https://github.com/cwbell33/SNL-PI/issues/new?template=source.yml)
**Ask your assistant:** "Add the dataset at this link: …" or "Is there research we can build on for this?"
**Starter tasks:** [way: add data or research](https://github.com/cwbell33/SNL-PI/labels/way%3A%20add%20data%20or%20research)

1. Search first: the [Data](https://cwbell33.github.io/SNL-PI/data.html) page lists every dataset.
2. A dataset gets its own entry: the data as CSV, a data dictionary, and a script that downloads it again. Check that its terms allow sharing (`governance/data-policy.md`). The `add-dataset` skill does the steps.
3. A study goes into the question it bears on, with the page number of what it finds. Peer-reviewed methods we can apply to local data are worth the most; the `framework-search` skill looks for them.

## Help with an open question
<!-- way: extend-question -->

**In short:** Pick up a question someone started and move it forward: a source, a date, a section, a counterargument.
**Good for:** Anyone with a few hours and curiosity. Subject knowledge helps but isn't required.
**Time:** An hour to an afternoon.
**You need:** A copy of the library and an AI assistant.
**Start here:** [The library](https://cwbell33.github.io/SNL-PI/library.html)
**Ask your assistant:** "What does the parking minimums question need next?"
**Starter tasks:** [way: help with a question](https://github.com/cwbell33/SNL-PI/labels/way%3A%20help%20with%20a%20question)

1. Every `TODO` on a question is a gap someone can fill. `python tools/snl.py queue` lists questions, most urgent first.
2. Say on the question's starter issue, or on Discord, what you're taking, so nobody doubles up.
3. Find the public source for what you add. Discord, email and memory are leads, never sources.
4. A question with no active owner can be adopted: ask a maintainer.

## Start a new question
<!-- way: new-question -->

**In short:** Ask a question about a decision coming up in the Puget Sound area, and lead the research on it.
**Good for:** People who follow a council, agency or bill and want an answer before the vote.
**Time:** A few minutes to suggest; ongoing to lead.
**You need:** To suggest, a browser. To lead, a copy of the library and an AI assistant.
**Start here:** [Suggest a question](https://github.com/cwbell33/SNL-PI/issues/new?template=question.yml)
**Ask your assistant:** "Start a new question about bus lane speeds."
**Starter tasks:** [way: new question](https://github.com/cwbell33/SNL-PI/labels/way%3A%20new%20question)

1. Tie it to a real decision: a bill, a vote or a plan, with a date if there is one. Questions on live bills come first.
2. Search first: someone may have started it.
3. The `new-contribution` skill creates it from the template. You own it: you answer for every word.

## Write a policy brief
<!-- way: write-brief -->

**In short:** Turn finished research into a short brief a council member or staffer would read, in your own words.
**Good for:** Clear writers. Policy, journalism, law and communications backgrounds help.
**Time:** A few evenings for a two-page brief.
**You need:** A copy of the library and an AI assistant, or just a GitHub account and a text editor.
**Start here:** [Library](https://cwbell33.github.io/SNL-PI/library.html)
**Ask your assistant:** "Help me write a brief on the MHA Accelerator question."
**Starter tasks:** [way: write a brief](https://github.com/cwbell33/SNL-PI/labels/way%3A%20write%20a%20brief)

1. Pick work that has a finding, then read it and its sources.
2. Write the draft yourself, as `brief-draft.md` in the project's folder, under the headings in `templates/publication.md`: recommendation, mission goal, evidence, strongest counterargument, limits.
3. The assistant can outline, check every number against the research, and argue the other side. It doesn't write the prose you sign. The `write-brief` skill keeps to that.
4. A brief is released only after the research behind it passes two reviews and a release approver signs it (`CONTRIBUTING.md`).

## Review others' work
<!-- way: review -->

**In short:** Check someone else's data, scripts or claims before they count as reviewed.
**Good for:** People with experience in data analysis, research methods or the subject. Maintainers make you a data or claims reviewer.
**Time:** One to three hours a review.
**You need:** A copy of the library and an AI assistant.
**Start here:** [Waiting for a review](https://cwbell33.github.io/SNL-PI/todo.html)
**Ask your assistant:** "Help me review this."
**Starter tasks:** [way: review](https://github.com/cwbell33/SNL-PI/labels/way%3A%20review)

1. Ask a maintainer to make you a reviewer: data (numbers, files, scripts), claims (text against sources), or both.
2. `python tools/snl.py review <folder> data` or `claims` starts the checklist. You record every result and the verdict yourself.
3. Nobody reviews their own work.

## Improve the website and tools
<!-- way: build -->

**In short:** Make the library easier to use: the website, the checker, the forms, the setup guides.
**Good for:** Developers, designers and anyone who got stuck and knows why.
**Time:** Varies.
**You need:** A copy of the library. Python 3.8 or newer; nothing else to install.
**Start here:** [Issues: enhancements and bugs](https://github.com/cwbell33/SNL-PI/issues?q=is%3Aopen+label%3Aenhancement%2Cbug)
**Ask your assistant:** "Show me the library in the browser pane next to this chat."
**Starter tasks:** [way: improve the tools](https://github.com/cwbell33/SNL-PI/labels/way%3A%20improve%20the%20tools)

1. `python tools/snl.py serve` runs the website on your computer and rebuilds it as you save.
2. The tools use Python's standard library only. Run `python tests/test_snl.py` and `python tools/snl.py check` before a pull request.
3. Changes to `tools/`, `tests/`, `.github/` and `governance/` need a maintainer's approval. Say what you changed and why in plain words.
4. Telling us where you got stuck is a contribution too: open an issue.
