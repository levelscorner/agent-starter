# Skill credits

Every skill copied from another project keeps its licence file in its folder. Versions are pinned to the commit we copied on 2026-10-27.

| Skill | Source | Licence | Version | Changed by us |
|---|---|---|---|---|
| i-have-adhd | https://github.com/ayghri/i-have-adhd | MIT | 0.3.0 (839872f) | no |
| antislop | https://github.com/miqdadbadjuber/anti-slop | MIT | 3.2.23 (5ca57fe) | no |
| antislop-code | https://github.com/miqdadbadjuber/anti-slop | MIT | 3.2.23 (5ca57fe) | no |
| antislop-copywriting | https://github.com/miqdadbadjuber/anti-slop | MIT | 3.2.23 (5ca57fe) | yes, see CHANGES.md |
| antislop-human | https://github.com/miqdadbadjuber/anti-slop | MIT | 3.2.23 (5ca57fe) | no |
| antislop-layoutmobile | https://github.com/miqdadbadjuber/anti-slop | MIT | 3.2.23 (5ca57fe) | yes, see CHANGES.md |
| antislop-ui | https://github.com/miqdadbadjuber/anti-slop | MIT | 3.2.23 (5ca57fe) | yes, see CHANGES.md |
| emil-design-eng | https://github.com/emilkowalski/skills | MIT | 2d22863 | no |
| break-ui | https://github.com/emilkowalski/skills | MIT | 2d22863 | no |
| find-skills | https://github.com/vercel-labs/skills | MIT | 533c7df | no |
| karpathy-coding | adapted from https://github.com/forrestchang/andrej-karpathy-skills | MIT (declared in its README and plugin.json; notice in LICENSE here) | 2c60614 | adapted by us |
| agent-starter-onboard | ours | MIT (ours) | 1.0 | written by us |
| agent-starter-status | ours | MIT (ours) | 1.0 | written by us |
| chotu-flow | ours; routes between mattpocock/skills (MIT) and our skills; the plain rules for his `to-questionnaire`, `chief-of-staff`, `research`, `pr` (after Humanlayer's `show-me`), `code-review`, `wait-what` and `triage` are in our own words, and keep his headings and fixed lines word for word so the flow is a superset of his skills | MIT (ours) | 1.0 | written by us |
| log-talk | ours | MIT (ours) | 1.0 | written by us |
| record-decision | ours; wraps mattpocock/skills `grilling` and `domain-modeling` (MIT) by name | MIT (ours) | 1.0 | written by us |
| area-spec | ours; wraps mattpocock/skills `to-spec` (MIT) by name, keeping his headings word for word; the template is the docs repo's own | MIT (ours) | 1.0 | written by us |
| area-tickets | ours; wraps mattpocock/skills `to-tickets` (MIT): its slicing rules in our own words, his headings word for word | MIT (ours) | 1.0 | written by us |
| build-ticket | ours; wraps mattpocock/skills `implement`, `implement-spec`, `tdd`, `code-review` (MIT) by name | MIT (ours) | 1.0 | written by us |
| ship-fold | ours | MIT (ours) | 1.0 | written by us |
| issue-handoff | ours; wraps mattpocock/skills `handoff` (MIT) by name | MIT (ours) | 1.0 | written by us |
| docs-librarian | ours | MIT (ours) | 1.0 | written by us |
| web-quality | adapted from https://github.com/affaan-m/everything-claude-code (rules/web) | MIT (notice in LICENSE here) | 25278e7 | adapted by us |

## Matt Pocock skills (headings kept word for word)

`chotu-flow`, `area-spec`, `area-tickets`, `record-decision`, `build-ticket`, `issue-handoff` and `skills/chotu-flow/house-rules.md` keep headings, fixed lines and steps from [mattpocock/skills](https://github.com/mattpocock/skills) version 1.3.1 word for word, under the MIT Licence. The copyright notice and permission notice required by that licence:

```
MIT License

Copyright (c) 2026 Matt Pocock

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

Source: https://github.com/mattpocock/skills (licence file on `main`, fetched 2 Dec 2026).

## Ideas borrowed into rules and skills

Written in our own words, with a link in the file that uses them: ponytail, caveman, humanizer, taste-skill, ui-ux-pro-max, superpowers, gstack, graphify, codex-plugin-cc, last30days, the Perplexity MCP server, Firecrawl, Zapier MCP, impeccable and Vercel's plugin. See `rules/*.md` for the links.

## Updating a skill

1. Copy the new upstream version into its folder.
2. Re-apply our additions listed in `CHANGES.md`.
3. Update the version in this table.
4. Run `bash scripts/check.sh`.
