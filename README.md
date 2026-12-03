---
type: Repo Guide
title: "agent-starter"
description: "The front page: what agent-starter is, who it is for, how to use it in 5 steps, what is where, and how to sync your tools."
---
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

## What is where

Agents start at [index.md](index.md): every doc here with one line each, written by `scripts/okf_index.py` from each doc's header.

| Path | What lives there | When an agent reads it |
|---|---|---|
| `AGENTS.md` | How to work in this repo: the rules to follow and this repo's own checks | First, every time |
| `index.md` | The list of every doc, one line each; generated, never edited by hand | To find a doc |
| `README.md` | This page, for people | When you are new here |
| `NEW-REPO.md` | The one prompt that starts a new repo from the template | When a repo is created |
| `CLAUDE.md` | One line, `@AGENTS.md`, so Claude Code reads AGENTS.md | Loaded by Claude Code |
| `okf.toml` | Which folders `okf_index.py` lists and which it leaves out | When the index changes |
| `package.json`, `rulesync*.jsonc` | The pinned sync tool (rulesync) and its two configs | When you run the sync |
| `LICENSE` | MIT for our own text | When you copy something |
| `rules/` | Short house rules: how we talk, code, research, plan, design, write docs, use git, stay safe | Every time |
| `skills/` | Longer guides that load when a task needs them | When the task matches |
| `templates/repo/` | The files every repo starts with | When a repo is created |
| `knowledge/` | Dated corrections agents keep getting wrong | When the topic comes up |
| `.rulesync/` | The sync tool's config | When you run the sync |
| `scripts/check.sh` | Checks this repo is complete and has nothing private in it | Before every commit |
| `scripts/skills_golden_test.py` | Runs each flow skill's golden tests in `tests/golden/`: a sample input in, the exact expected output out. Offline, standard library only | When a skill or its script changes (`check.sh` runs it) |
| `scripts/okf_index.py` | Writes and checks each docs folder's `index.md` (Google's OKF v0.2), so agents can find every doc | After adding or changing a doc |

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

## Rules of this repo

- Plain words. Short sentences. No em dashes.
- Nothing private ever goes in. `scripts/check.sh` fails on private paths and secret patterns.
- Skills from other projects keep their licence and are listed in `skills/CREDITS.md`.

## Licence

MIT for our own text. Each copied skill keeps its own licence (see `skills/CREDITS.md`).
