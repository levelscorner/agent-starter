# agent-starter

One set of rules and skills that every AI coding agent can follow: Claude Code, Codex, Cursor, Grok, Hermes, and the next one.

Write a rule once here. A sync tool (rulesync) turns it into each agent's own file. A new repo starts from the template, so every repo opens the same way for a person and for an agent.

## Who it is for

- People who use more than one AI agent and are tired of each one behaving differently.
- New teammates, human or AI, who need to know how to work in a repo on day one.

## Use it in 5 steps

1. Copy `templates/repo/` into your repo, or create a new repo from this template (see `NEW-REPO.md`).
2. Fill in `README.md`, `AGENTS.md` and `STATE.md` for your project.
3. Install rulesync: `npm install` in this repo (the version is pinned).
4. Run `bash scripts/sync.sh` to write each agent's files. It stops before replacing any file you already have (see "Sync your tools" below).
5. For cloud bots that read no files (Grok Bot, ChatGPT dots), add one standing instruction: "Before any job, read AGENTS.md in this repo."

## What is in here

| Folder | What it holds | When an agent reads it |
|---|---|---|
| `rules/` | Short house rules: how we talk, code, research, design, use git, stay safe | Every time |
| `skills/` | Longer guides that load when a task needs them | When the task matches |
| `templates/repo/` | The files every repo starts with | When a repo is created |
| `knowledge/` | Dated corrections agents keep getting wrong | When the topic comes up |
| `.rulesync/` | The sync tool's config | When you run the sync |
| `scripts/check.sh` | Checks this repo is complete and has nothing private in it | Before every commit |
| `scripts/okf_index.py` | Writes and checks each docs folder's `index.md` (Google's OKF v0.2), so agents can find every doc | After adding or changing a doc |
| `scripts/skill_pipeline.py` | Proposes a short when-to-use line, runs trigger tests, and updates the skills index | When a skill is added or changed |

## Sync your tools

```bash
npm install
bash scripts/status.sh                                      # what a sync would change
bash scripts/sync.sh                                        # every tool, in your home folder
npx rulesync generate -c rulesync.cursor.jsonc -o ../my-repo   # Cursor rules, per repo
```

**Warning:** the sync replaces `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md` and `~/.grok/AGENTS.md`. If you already have your own rules there, `sync.sh` lists them and stops. Move what you want to keep into this repo's `rules/`, then run `bash scripts/sync.sh --yes`. It backs every replaced file up to `~/.agent-starter-backup/<time>/` first.

The first command writes the shared rules and skills into each tool's user folder:

| Tool | Rules | Skills |
|---|---|---|
| Claude Code | `~/.claude/CLAUDE.md`, `~/.claude/rules/` | `~/.claude/skills/` |
| Codex | `~/.codex/AGENTS.md` | `~/.agents/skills/` |
| Grok Build | `~/.grok/AGENTS.md`, `~/.grok/rules/` | `~/.grok/skills/` |
| Cursor | per repo, second command | `~/.cursor/skills/` |
| Hermes | reads the repo's AGENTS.md | `~/.hermes/skills/` |

It never touches a repo's own `AGENTS.md`, and it never deletes a skill it did not make. Cursor cannot read user-level rules from a file, so its rules go into each repo's `.cursor/rules/` with the second command.

Both configs set `"delete": false`. Keep it that way: with delete on, rulesync removes every skill it did not create.

## Skill pipeline

When a skill under `skills/` is added or changed, GitHub Actions runs `scripts/skill_pipeline.py`. You can run the same script on any skills folder:

```bash
python3 scripts/skill_pipeline.py --root skills --all
python3 scripts/skill_pipeline.py --root /path/to/skills --all --config skill-pipeline.toml
```

It proposes a one-line when-to-use description and writes it beside the skill. It does not edit `SKILL.md`. Trigger tests use a language model when `XAI_API_KEY` or `ANTHROPIC_API_KEY` is set. With neither key, they use a keyword check and the report says so. Money, payment, security, and safety skills are flagged for a person to review. A weekly run repeats every trigger test and reports drift. The workflow never merges.

## Rules of this repo

- Plain words. Short sentences. No em dashes.
- Nothing private ever goes in. `scripts/check.sh` fails on private paths and secret patterns.
- Skills from other projects keep their licence and are listed in `skills/CREDITS.md`.

## Licence

MIT for our own text. Each copied skill keeps its own licence (see `skills/CREDITS.md`).
