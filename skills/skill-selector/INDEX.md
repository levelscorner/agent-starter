# Skill index

`index.json` holds one record per installed skill or command (1,009 today). Code filters it with zero model tokens; agents never read it whole. It ships inside this skill's folder, so every tool that syncs the skill gets the selector and the index together.

## A record

`name`, `source` (`library`, `claude-skills`, `claude-commands`, `claude-plugin:<name>`), `kind`, `category` (1 Engineering spine, 2 Money path, 3 Growth layer, 4 Glue, 5 Product and UI, 6 Unmapped / other), `area`, `confidence` of that category, `tags` (dev or non-dev, technical or non-technical), `keywords`, `status` (library, other, quarantined) with `status_reason`, `precedence` (3 library, 4 other, 5 quarantined; 1 is the owner's rules, 2 house drafts), a description of 200 characters or less, `load` (the file under its source) and `hash` of that file.

## The catalog the builder reads

A JSON list; [catalog.sample.json](catalog.sample.json) has three entries. Each entry: `name`, `source`, `kind` (skill or command), `category` (1 to 6), `area`, `description`, `status` (house, library or other), `risk` (a sentence, or null), `risk_class` (quarantine, cost or null), `confidence` (high, medium or low), and optionally `not_skill` (true for stray files), `path` (a local file, read only to hash it) and `load`.

## Rebuild

- `python3 build_skill_index.py --catalog <catalog.json> --scrub <terms file>`. Only changed records are rewritten. `--check` exits 1 when the index is stale.
- `--scrub` names a file kept outside this repo: one `word<TAB>replacement` per line, for the product, org and site names that must never reach a public index. Secret-shaped variable names are scrubbed without it.
- House drafts (private) never go into this index. A private checkout keeps its own index with them: `--catalog <catalog.json> --include-house --out <private index>`, then `select_skills.py --index <private index> --root house=<dir>`.
- `--rescrub` cleans the existing index with the same rules, without a catalog.
