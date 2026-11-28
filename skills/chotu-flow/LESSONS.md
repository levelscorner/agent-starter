# Lessons from running the flow

Each lesson came from running this flow on itself, stage by stage. Each line ends with its home: the skill and a phrase that skill's `SKILL.md` must contain. `python3 flow.py lessons` fails when a home is missing, so a lesson cannot be dropped by an edit.

Format: `- **L<n>** <stage>. <lesson> → \`<skill>\`: "<phrase>"`

- **L1** Decide. Before a ruling home existed, there was nowhere to record a decision ahead of the spec. The owner's words went in the spec's "Decisions so far" and the first ticket landed them. → `record-decision`: "Decisions so far"
- **L2** Spec. Pocock's `to-spec` and `to-tickets` are user-only, so an agent cannot call them; the house skills are agent-callable and self-contained. → `area-spec`: "user-only"
- **L3** Spec. Pocock's setup had never run in the docs repo, so a "needs owner" label did not exist; an existing label was reused, and the config names it. → `area-spec`: "waiting_on_owner"
- **L4** Spec. With no area page, "today" was gathered from scattered docs. Once the page exists, "today" is a copy of it. → `area-spec`: "copy them"
- **L5** Tickets. "Go ahead with tickets" approved the spec, not the breakdown; they are two separate approvals. → `area-tickets`: "second yes"
- **L6** Tickets. `gh` 2.102 creates the sub-issue and its native blocking links in one call, so tickets publish in dependency order with no second wiring pass. → `area-tickets`: "--blocked-by"
- **L7** Tickets. A pull request cannot be a native blocker; the call fails. A wait on a PR goes in the body. → `area-tickets`: "Also waits for"
- **L8** Tickets. The area label did not exist, so it had to be created first. → `area-tickets`: "area label"
- **L9** Build. The first review request went out inside a cross-session message, breaking "messages only ping". It belongs on the PR, then a ping. → `chotu-flow`: "then the ping"
- **L10** Build. The sync line in the state file waits until after the merge: many open PRs edit that file, and an early line conflicts. → `chotu-flow`: "after the merge"
- **L11** Build. `gh pr merge --match-head-commit` needs the full SHA; a short one fails. Guarding the merge with the reviewed head proves the merged code is the reviewed code. → `chotu-flow`: "40-character"
- **L12** Ship. A ticket's state-file line rides with the next docs PR, so the owner never merges a one-line PR; the ticket says where it went. → `chotu-flow`: "next docs PR"
- **L13** Build. A docs-only PR merged with its decision check but without the signed review, because the gate table listed only one gate. Every merge now runs the gates check first. → `chotu-flow`: "Gates check"
- **L14** Talk. Before the log folder existed, a talk in the middle of a build was captured as a comment on its spec. → `log-talk`: "comment on its spec"
- **L15** Any. Before filing a gap, ask whether someone already owns it, and link that owner. → `chotu-flow`: "already covers"
- **L16** Build. A blocking PR kept moving after the brief named its head; the new text changed a fact. Read every blocker at its current head, not the head in the brief. → `chotu-flow`: "current head"
- **L17** Build. A draft can be built before its blocker merges when `git merge-tree --write-tree` shows it merges cleanly. → `chotu-flow`: "merge-tree"
- **L18** Decide. "Open" has two shapes: a number with no settled value is not a fact; a settled number the owner reopened stays a fact with an open note. → `record-decision`: "[open."
- **L19** Decide. Values copied from code sit in code spans; tagging them with the decided key would let a fix-up run overwrite the code's number. → `record-decision`: "code spans"
- **L20** Build. The facts check's first real failures were in the page written for it. Run the checks on the area page before calling it done. → `chotu-flow`: "before calling the page done"
- **L21** Build. A ticket named a file format the CI could not read; the build used another. Name a format by its reason and check the CI runtime first. → `chotu-flow`: "CI runtime"
- **L22** Any. A generic skill router sent a build to a test runner the repo does not use. Name the repo's own check commands. → `chotu-flow`: "commands.check"
- **L23** Any. A fresh agent spent most of its start budget on one long file. Read the issue body's top block, not the comments; keep index files short. → `chotu-flow`: "not its comments"
- **L24** Any. These skills live in a public repo, so repo names, logins and labels live in the docs repo's own settings file; the skill ships only an example. → `chotu-flow`: "flow.toml"
- **L25** Build. Every bot posts under one GitHub login, so a login cannot prove who said yes. The owner's yes is the owner's quoted words. → `chotu-flow`: "never inferred from a login"
- **L26** Build. The first real signed review used `Verdict:` and `Head reviewed:` lines instead of the documented shape. The gates check reads both; the skill teaches one. → `chotu-flow`: "**Decision:** approve"
- **L27** Build. The sandbox proof run had no comment format, so no check could see it. The skill names one. → `chotu-flow`: "Proof run: sandbox"
