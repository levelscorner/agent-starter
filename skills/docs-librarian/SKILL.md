---
name: docs-librarian
description: Use right after a pull request merges (the sync steps) and once a week (the sweep): regenerated indexes, the state line, area changelogs for merged PRs, and a home for every doc.
---

# docs-librarian

The librarian keeps the disk true. After each merge it writes the **sync**; once a week its **sweep** finds docs with no home and merged changes that never reached their area page. Stage map and settings: `chotu-flow`.

**Wraps:** nothing in Matt Pocock's set; his skills end at the merge. **Where ours differs:** this is the write-back after the merge, the step that keeps area pages and the state file current.

**Who:** any agent, after claiming the sync or sweep issue, if there is one.

## After every merge

The docs repo's sync (`librarian.sync_workflow`, run on every merge) regenerates the index, tag pages, aliases and each area's section 9, and writes the state line after the merge, never before. It opens a PR with those changes and never pushes to main; like every docs PR, only the owner merges it. It opens that PR with a token that starts workflows (a repo secret, never the workflow's built-in `GITHUB_TOKEN`), so the PR's required CI runs; without that secret the job stops with a clear message and changes nothing. The state line waits for the merge because many open PRs edit the state file, and an early line conflicts. The sync owns that line, so a PR never adds its own state line. The line records a merge, not a decision: under the shared docs rule, decisions reach the state file only through the owner's approved digest. The librarian checks that the sync ran; it does not do the sync a second time.

1. `gh run list --repo <docs repo> --workflow <librarian.sync_workflow> --json databaseId,headSha,status,conclusion > runs.json`
2. `python3 <this skill's folder>/librarian.py synced runs.json --merge <merge commit sha>` prints `synced`, or what failed.
3. NOT SYNCED: read the run's log, fix the cause, and re-run the workflow. Synced: the run's PR is open, and goes to the owner like any docs PR. With no sync workflow at all, run the repo's own regenerate commands and `commands.check` by hand, once, in one small docs PR.

Done when `librarian.py synced` prints `synced` for the merge.

## Once a week

1. **Docs with no home.** `python3 librarian.py orphans --root <docs repo>` reads the files git tracks, and skips what `librarian.skip` names: every `index.md`, but only the root `README.md`, so a dated plan's README still counts. Each orphan gets its area (an `area:` header, or a link from the area page), or moves to `paths.no_home`.
2. **Changes missing from an area.** For each repo: `gh pr list --repo <repo> --state merged --search "merged:>=<last sweep date>" --json number,url,title,body > merged-<repo>.json`; then `python3 librarian.py gaps merged-<repo>.json --root <docs repo>`. Each gap becomes a ticket, or a line in one, labelled with its area.
3. **Report** on the sweep issue: the number of orphans, gaps and tickets opened, with links.

Done when the counts are posted and every orphan and gap has a home or a ticket.
