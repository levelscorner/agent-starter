"""The guard, shared by the chotu-flow scripts (standard library only, Python 3.11+).

The chotu flow acts only in a repo whose origin remote is on github.com under guard.org (the coordinator's
call, 1 Dec 2026). Anywhere else, such as a personal repo or a folder that is not a git repo, the flow prints
one line, falls back to the plain Pocock flow and writes nothing to the org's docs repo.

The remote is read with `git remote get-url origin`, run as an argument list with no shell, in the folder the
script runs in, with every GIT_* variable removed so only the repo's own config answers.
"""
import os
import re
import subprocess

# https://github.com/<org>/<repo>[.git], ssh://git@github.com/<org>/<repo>[.git], git@github.com:<org>/<repo>[.git]
REMOTE = re.compile(r"(?:(?:https?|ssh)://(?:[^@/\s]+@)?github\.com(?::\d+)?/|(?:[^@/\s:]+@)?github\.com:)"
                    r"(?P<org>[A-Za-z0-9-]+)/(?P<repo>[A-Za-z0-9._-]+?)(?:\.git)?/?", re.I)


def origin_url(cwd=None):
    """The origin remote's URL as git prints it, or None: no git, no repo, no origin."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    try:
        proc = subprocess.run(["git", "remote", "get-url", "origin"], cwd=cwd, env=env,
                              capture_output=True, text=True, timeout=10, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return None
    url = proc.stdout.strip()
    return url if proc.returncode == 0 and url else None


def owner_repo(url):
    """(org, repo) of a github.com remote URL, or None for any other URL."""
    m = REMOTE.fullmatch(url or "")
    return (m.group("org"), m.group("repo")) if m else None


def check(conf, cwd=None):
    """(ok, the line to print): ok only when origin is a repo under guard.org on github.com."""
    org, docs = conf["guard"]["org"], conf["guard"]["docs"]
    found = owner_repo(origin_url(cwd))
    if found and found[0].lower() == org.lower():
        return True, f"guard: {found[0]}/{found[1]}, so the chotu flow applies"
    return False, f"not a {org} repo: using the plain Pocock flow; nothing is written to {docs}"
