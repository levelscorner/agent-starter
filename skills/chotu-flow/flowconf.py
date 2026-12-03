"""Shared settings loader for the chotu-flow scripts (standard library only, Python 3.11+).

Defaults come from config.example.toml next to this file, so they have one home.
A repo's own docs/agents/flow.toml overrides them key by key. flow.py, which is given
no docs root, reads that file from the base branch: the checkout it runs in is the
pull request, and a pull request must not be able to rewrite its own gates.
"""
import subprocess
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXAMPLE = HERE / "config.example.toml"
REPO_CONFIG = Path("docs/agents/flow.toml")
BASE_REFS = ("origin/main", "main", "origin/master", "master")


def _merge(base, over):
    out = dict(base)
    for key, value in over.items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = _merge(out[key], value)
        else:
            out[key] = value
    return out


def _git(root, *args):
    return subprocess.run(["git", "-C", root, *args], capture_output=True)


def git_root(start):
    top = _git(str(start), "rev-parse", "--show-toplevel")
    if top.returncode != 0:
        return None
    return top.stdout.decode().strip()


def config_note():
    """A line when the skill is not running inside the repo it gates.

    An installed copy lives outside that repo. Git is then run from the working
    directory (the repo under review). When neither place is a git repo, the
    caller must pass --config.
    """
    here, cwd = git_root(HERE), git_root(Path.cwd())
    if cwd and cwd != here:
        return f"config: base {Path(cwd).name}"
    if not cwd and not here:
        return f"config: no base found for {Path.cwd().name}; pass --config"
    return None


def base_config_text():
    """docs/agents/flow.toml as committed on the base branch, or None when it is not there.

    Git starts at the working directory, then the skill folder, so an installed
    copy still reads the repo it was pointed at. The working tree is never read.
    The base is the remote's default branch, then origin/main, then main.
    """
    roots = []
    for start in (Path.cwd(), HERE):
        root = git_root(start)
        if root and root not in roots:
            roots.append(root)
    if not roots:
        return None
    root = roots[0]
    refs = []
    sym = _git(root, "symbolic-ref", "--short", "refs/remotes/origin/HEAD")
    if sym.returncode == 0 and sym.stdout.strip():
        refs.append(sym.stdout.decode().strip())
    refs += [ref for ref in BASE_REFS if ref not in refs]
    rel = REPO_CONFIG.as_posix()
    for ref in refs:
        show = _git(root, "show", f"{ref}:{rel}")
        if show.returncode == 0:
            return show.stdout.decode()
    return None


def load(path=None, root=None):
    """Return the settings: example defaults, then one override.

    --config names that file. A --root is a docs repo the caller pointed at, and
    its docs/agents/flow.toml is the override. With neither, the override is the
    base branch's copy, not the checkout the command is running in.
    """
    with EXAMPLE.open("rb") as f:
        conf = tomllib.load(f)
    if path:
        cand = Path(path)
        if not cand.is_file():
            sys.exit(f"error: config not found: {cand}")
        with cand.open("rb") as f:
            return _merge(conf, tomllib.load(f))
    if root is not None:
        cand = Path(root) / REPO_CONFIG
        if cand.is_file():
            with cand.open("rb") as f:
                return _merge(conf, tomllib.load(f))
        return conf
    text = base_config_text()
    if text is None:
        return conf
    return _merge(conf, tomllib.loads(text))


def sibling_skill(name):
    """Path of a sibling skill folder, or None when that skill is not installed."""
    p = HERE.parent / name
    return p if (p / "SKILL.md").is_file() else None
