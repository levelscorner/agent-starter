"""Shared settings loader for the chotu-flow scripts (standard library only, Python 3.11+).

Defaults come from config.example.toml next to this file, so they have one home.
A repo's own docs/agents/flow.toml overrides them key by key.
"""
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXAMPLE = HERE / "config.example.toml"
REPO_CONFIG = Path("docs/agents/flow.toml")


def _merge(base, over):
    out = dict(base)
    for key, value in over.items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = _merge(out[key], value)
        else:
            out[key] = value
    return out


def load(path=None, root=None):
    """Return the settings: example defaults, overridden by the repo's flow.toml if found."""
    with EXAMPLE.open("rb") as f:
        conf = tomllib.load(f)
    candidates = [Path(path)] if path else [Path(root or ".") / REPO_CONFIG]
    for cand in candidates:
        if cand.is_file():
            with cand.open("rb") as f:
                return _merge(conf, tomllib.load(f))
        if path:
            sys.exit(f"error: config not found: {cand}")
    return conf


def sibling_skill(name):
    """Path of a sibling skill folder, or None when that skill is not installed."""
    p = HERE.parent / name
    return p if (p / "SKILL.md").is_file() else None
