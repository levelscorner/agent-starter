---
name: docs-librarian
description: Use right after a pull request merges (the sync steps) and once a week (the sweep): regenerated indexes, the state line, area changelogs for merged PRs, and a home for every doc.
---

# docs-librarian

The librarian keeps the disk true. After each merge it writes the **sync**; once a week its **sweep** finds docs with no home and merged changes that never reached their area page. Stage map and settings: `chotu-flow`.

**Wraps:** nothing in Matt Pocock's set; his skills end at the merge. **Where ours differs:** this is the write-back after the merge, the step that keeps area pages and the state file current.

**Who:** any agent, after claiming the sync or sweep issue, if there is one.

## After every merge

1. Start from fresh main: `git pull --ff-only` in the docs repo.
2. Regenerate what the docs repo generates (index, tag pages, aliases, each area's section 9) with its own commands, then run every command in `commands.check`.
3. Write the state line after the merge, never before: many open PRs edit the state file, and an early line conflicts. `python3 <this skill's folder>/librarian.py state-line --date <YYYY-MM-DD> --what "<one line>" --link <PR URL>` prints it; it goes under `librarian.state_heading`, newest first. A ticket with no docs PR of its own puts its line in the next docs PR and says where it went.
4. Open one small docs PR for the regenerated files and the line, if anything changed.

Done when that PR is open with every check passing, or nothing needed to change.

## Once a week

1. **Docs with no home.** `python3 librarian.py orphans --root <docs repo>`. Each orphan gets its area (an `area:` header, or a link from the area page), or moves to `paths.no_home`.
2. **Changes missing from an area.** For each repo: `gh pr list --repo <repo> --state merged --search "merged:>=<last sweep date>" --json number,url,title,body > merged-<repo>.json`; then `python3 librarian.py gaps merged-<repo>.json --root <docs repo>`. Each gap becomes a ticket, or a line in one, labelled with its area.
3. **Report** on the sweep issue: the number of orphans, gaps and tickets opened, with links.

Done when the counts are posted and every orphan and gap has a home or a ticket.
