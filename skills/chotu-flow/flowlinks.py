"""Links with numbers, shared by the chotu-flow scripts (standard library only, Python 3.11+).

Every log line, ruling and resolution comment carries its links with numbers: an issue, a pull request
or a ruling. Each kind is written one way, the way house-rules.md shows it, so an agent writing by hand
gets the same text.
"""
import re

ISSUE_URL = re.compile(r"^https://github\.com/([\w.-]+/[\w.-]+)/issues/(\d+)$")
PR_URL = re.compile(r"^https://github\.com/([\w.-]+/[\w.-]+)/pull/(\d+)$")
SHORT = re.compile(r"^#(\d+)$")
RULING = re.compile(r"^RUL-(\d+)$")
FORMS = "an issue or PR URL, #<n> for an issue in the docs repo, or RUL-<n>"


def parse(text, docs_repo):
    """(kind, markdown) for one link: kind is issue, pr or ruling. ValueError says why it is not one."""
    t = text.strip()
    if m := ISSUE_URL.match(t):
        return "issue", f"[#{m.group(2)}]({t})"
    if m := PR_URL.match(t):
        return "pr", f"[PR #{m.group(2)}]({t})"
    if m := SHORT.match(t):
        if not docs_repo or docs_repo.startswith("OWNER/"):
            raise ValueError(f"'{t}' needs repos.docs set in docs/agents/flow.toml; pass the full issue URL instead")
        return "issue", f"[#{m.group(1)}](https://github.com/{docs_repo}/issues/{m.group(1)})"
    if m := RULING.match(t):
        return "ruling", f"RUL-{int(m.group(1)):02d}"
    raise ValueError(f"'{t}' is not a link with a number; use {FORMS}")


def parse_all(texts, docs_repo, flag="--link"):
    """([markdown], [errors]) for a list of links, keeping their order."""
    links, errors = [], []
    for t in texts:
        try:
            links.append(parse(t, docs_repo)[1])
        except ValueError as e:
            errors.append(f"{flag}: {e}")
    return links, errors
