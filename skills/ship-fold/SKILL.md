---
name: ship-fold
description: Stage 5 of chotu-flow. Use when a spec's last ticket has merged: prove every Done-when check on the live app, fold the spec's change into the area page, and close the spec and its tickets.
---

# ship-fold

Ship means deployed, with every "Done when" check passing on the live app; "all PRs merged" is not shipped. Then the spec's change becomes the area page's plain current text and the spec closes, so the issue stops being a second truth. This is the second time a change reaches the area page; the first was at decide. Stage map, claim rules and settings: `chotu-flow`.

**Wraps:** nothing in Matt Pocock's set; his flow ends when `implement-spec` merges. **Where ours differs:** that merge is not the end here. The fold writes the change back to the area page, and the issues close only after it.

**Who:** any agent, after claiming the spec. The owner confirms the epic is done.

## Steps

1. **Claim the spec** with `flow.py claim` (`chotu-flow`).
2. **Prove.** Run each "Done when" check on the deployed app and tick it with its proof: a link, or "measured" or "seen" with the number. A check that fails reopens work as a ticket; nothing is folded.
3. **Ready?** `gh issue view <spec> --json number,title,body,state > spec.json`; `gh api repos/<owner>/<repo>/issues/<spec>/sub_issues > tickets.json`; then `python3 <this skill's folder>/ship.py ready spec.json tickets.json` prints READY.
4. **Fold.** `python3 ship.py fold spec.json` lists one edit per changed section. In one docs PR: write each as plain current text in the area page; move the "Decided, not live" line to "Live"; the decided and live numbers now match, so their gap line leaves; add one changelog line; section 9 drops the spec.
5. **Check.** Run the docs repo's checks (`commands.check`); no closed spec may stay listed in section 9.
6. **Close** after the docs PR merges: the spec and each ticket, each with a resolution comment (the answer in 3 to 5 lines, and the link to the area page commit). Release the claim with `--status done`.

Done when the area page says what is live, its docs PR has merged, and the spec and every ticket are closed with links.
