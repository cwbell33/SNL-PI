# Data sharing policy

This repository is public. Everything committed, and every comment on GitHub, is published, and stays in the history even after it's deleted. This policy says what may be shared here. It covers data, text, images and comments.

## The five rules

1. **Assume it's published for good.** If it shouldn't be public, don't commit it, and don't paste it into a GitHub comment.
2. **Share only what we're allowed to share.** Someone else's data goes in only if its terms allow redistribution. Otherwise commit the script that downloads it, and a link.
3. **Nothing about private individuals.** No names, contact details or identifying records of people who aren't acting in a public role.
4. **Quote briefly, link the rest.** Short quotations with a page number; never whole documents.
5. **When unsure, leave it out and ask a maintainer.** A missing file is easy to add later. A published one can't be taken back.

## What may be committed

| Kind | Commit a copy? | How |
| --- | --- | --- |
| U.S. federal government data (Census, BLS, HUD) | Yes | Public domain. `license`: "Public domain (U.S. government work)". |
| City of Seattle Open Data Portal (data.seattle.gov) | Yes | The City's Open Data Policy publishes portal datasets without license requirements or restrictions on use. `license`: "Open data, no restrictions (City of Seattle Open Data Policy)", with the dataset's portal link. |
| Laws, official rates and schedules (municipal code, fee tables, budgets), and figures from official public reports | Yes, as facts with a citation | Cite the code section, or the report with page numbers. Copy the figures, not the report's text or design. `license`: "Public law or public record (cited source)". |
| Other government web pages and reports (City, county, state, agencies) | Check first | Look for the site's terms of use. Some restrict reuse; King County's website terms, for example, require written permission to republish web content. If terms are unclear, commit the script and link, write `TODO` in `license`, and ask a maintainer. |
| Academic or think-tank data | Only if its license allows (for example CC BY) | Otherwise, commit the script and link, or derived summaries if the terms allow them. |
| Commercial data (for example rent, listing or property data from paid or private providers) | No raw data | Summaries only where the provider's terms allow them, with credit. Otherwise cite and describe. |
| Anything received privately (from a developer, an agency contact, an employer, under an NDA or "not for publication") | Never | Ask the source to publish it, or find a public equivalent. |
| Papers and reports (PDFs) | Never | Link to the publisher's page. The checker refuses PDFs. |
| Quotations | Short ones | At most about 40 words per quotation, a few per source, always with a page or table. Otherwise paraphrase. |
| Images and charts | Our own, or openly licensed | Credit the source of the data or image. No screenshots of other people's charts. |

## Private individuals

- **Never commit** names, addresses, contact details, birth dates, ID numbers or photos of private individuals. That covers data and text alike. It includes, for example:
  - property owner or taxpayer names from assessor data
  - permit applicants and contractors who are individuals
  - parties in eviction or court records
  - complainants, victims and suspects in police or 911 data
  - members of the public who testified at a hearing
  - people in Discord or email conversations
- **May be named:** public officials acting in their role, organizations, and people speaking for an organization in public.
- **Small numbers can identify people.** When a table counts people or households in a small area or group, show counts under 10 as "<10".
- **Voter files: never,** not even extracts.
- **Members:** `governance/contributors.json` holds only a GitHub username, the name the member chose to show, a level, topics and reviews, and, if the member chooses, a public profile they write themselves: up to 6 short areas of expertise, a one-line background, the topics they care about and the ways they'd like to help. No member's contact details go anywhere in the repository; the checker refuses emails, phone numbers, links and @usernames in a profile.

## Discord, email and private conversations

They're leads, never sources. Don't quote them, or name the people in them, in committed files or GitHub comments without their permission. Cite the public record instead.

## Recording the terms

Every dataset states its terms in `license`, using one of the phrases above, or the source's own license name (for example "CC BY 4.0 (publisher name)"). Write `TODO` with a reason when they aren't confirmed yet. A `TODO` is tagged "Has TODOs", and the data reviewer's `terms` check can't pass until it's resolved.

## What is checked, and by whom

| Check | By |
| --- | --- |
| Keys and passwords, PDFs, spreadsheets and archives, files over 20 MB, personal-data column names (names, contact details, birth dates, ID numbers, owner and applicant names), and member entries with extra fields | The checker, on every pull request |
| Terms allow sharing, nothing identifies a private person, small counts suppressed | The data reviewer (`terms` and `no-personal-data` in `templates/data-review.md`) |
| Quotations short and cited, no private individuals named, nothing from private conversations | The claims reviewer |

## If something is shared by mistake

1. **Tell a maintainer privately,** for example by Discord direct message. Don't point it out in a public comment.
2. **The maintainer removes it at once,** in a new commit.
3. **History still holds it.** For personal data, secrets, or material a rights holder asks us to remove, the maintainer also rewrites the history and asks GitHub Support to purge cached views and pull request references ("Removing sensitive data from a repository" in GitHub's documentation). A leaked key or password is changed at once, whatever else happens.
4. **Requests from others,** such as a person named in the data or a rights holder: a maintainer replies within a week, and removes the material if the request is valid.
5. **Log the correction** in the affected work's notes, without repeating the removed material, as the "correctable" tenet asks.
