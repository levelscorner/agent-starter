"""Read and update the two-level skills index.

INDEX.md and index.json keep one section per area. A change rewrites only the
areas it touches. The other areas stay byte for byte.
"""
from __future__ import annotations

import json
from pathlib import Path

HEADER = (
    "# Skills index\n\n"
    "Area routers, then the skills in each area. "
    "The pipeline rewrites only the area a change touches.\n\n"
)


def load_index(path: Path) -> dict:
    if not path.is_file():
        return {"version": 1, "areas": {}}
    return json.loads(path.read_text(encoding="utf-8"))


def render_section(title: str, skills: list[dict]) -> str:
    lines = [f"## {title}", ""]
    if not skills:
        lines.append("- (none)")
    else:
        for skill in skills:
            line = f"- {skill['name']}: {skill['when_to_use']}"
            marks = []
            if skill.get("split"):
                marks.append("split")
            if skill.get("review"):
                marks.append(", ".join(skill["review"]) + ", human review")
            if marks:
                line += " (" + "; ".join(marks) + ")"
            lines.append(line)
    lines.append("")
    return "\n".join(lines) + "\n"


def splice_markdown(text: str, title: str, section: str) -> str:
    lines = text.splitlines(keepends=True)
    start = None
    for i, line in enumerate(lines):
        if line.strip() == f"## {title}":
            start = i
            break
    if start is None:
        base = text if text.endswith("\n") else text + "\n"
        return base + "\n" + section
    end = len(lines)
    for j in range(start + 1, len(lines)):
        if lines[j].startswith("## "):
            end = j
            break
    return "".join(lines[:start]) + section + "".join(lines[end:])


def dump_at(obj: dict, cont_indent: int) -> str:
    raw = json.dumps(obj, indent=2, ensure_ascii=False)
    pad = " " * cont_indent
    lines = raw.split("\n")
    return lines[0] + "".join("\n" + pad + line for line in lines[1:])


def skip_ws(text: str, i: int) -> int:
    while i < len(text) and text[i] in " \t\r\n":
        i += 1
    return i


def scan_string(text: str, i: int) -> int:
    i += 1
    while i < len(text):
        if text[i] == "\\":
            i += 2
            continue
        if text[i] == '"':
            return i + 1
        i += 1
    raise ValueError("unterminated string")


def skip_value(text: str, i: int) -> int:
    if text[i] == '"':
        return scan_string(text, i)
    if text[i] == "{":
        _items, end = object_items(text, i)
        return end
    if text[i] == "[":
        return skip_array(text, i)
    j = i
    while j < len(text) and text[j] not in ",}] \t\r\n":
        j += 1
    return j


def skip_array(text: str, i: int) -> int:
    j = i + 1
    while j < len(text):
        j = skip_ws(text, j)
        if text[j] == "]":
            return j + 1
        j = skip_value(text, j)
        j = skip_ws(text, j)
        if text[j] == ",":
            j += 1
            continue
        if text[j] == "]":
            return j + 1
        raise ValueError("broken json")
    raise ValueError("truncated json")


def object_items(text: str, start: int) -> tuple[list[tuple[str, int, int]], int]:
    items = []
    i = start + 1
    while i < len(text):
        i = skip_ws(text, i)
        if text[i] == "}":
            return items, i + 1
        if text[i] != '"':
            raise ValueError("expected a key")
        key_end = scan_string(text, i)
        key = json.loads(text[i:key_end])
        i = skip_ws(text, key_end)
        if text[i] != ":":
            raise ValueError("expected a colon")
        i = skip_ws(text, i + 1)
        value_start = i
        value_end = skip_value(text, i)
        items.append((key, value_start, value_end))
        i = skip_ws(text, value_end)
        if text[i] == ",":
            i += 1
            continue
        if text[i] == "}":
            return items, i + 1
    raise ValueError("truncated object")


def replace_area_json(text: str, area_id: str, payload: dict) -> str:
    """Replace one area value. Every other byte stays as it was."""
    root = skip_ws(text, 0)
    areas_start = None
    for key, value_start, _value_end in object_items(text, root)[0]:
        if key == "areas":
            areas_start = value_start
            break
    if areas_start is None or text[areas_start] != "{":
        raise ValueError("index.json has no areas object")
    items, _end = object_items(text, areas_start)
    fresh = dump_at(payload, 4)
    for key, value_start, value_end in items:
        if key == area_id:
            return text[:value_start] + fresh + text[value_end:]
    piece = f'"{area_id}": {fresh}'
    if not items:
        return text[: areas_start + 1] + "\n    " + piece + "\n  " + text[areas_start + 1 :]
    _key, _start, last_end = items[-1]
    return text[:last_end] + ",\n    " + piece + text[last_end:]


def area_payload(title: str, skills: list[dict]) -> dict:
    return {"title": title, "skills": skills}


def render_full_json(config, by_area: dict[str, list[dict]]) -> str:
    lines = ["{", '  "version": 1,', '  "areas": {']
    blocks = []
    for area in config.areas:
        payload = area_payload(area.title, by_area.get(area.id, []))
        blocks.append(f'    "{area.id}": {dump_at(payload, 4)}')
    lines.append(",\n".join(blocks))
    lines.append("  }")
    lines.append("}")
    return "\n".join(lines) + "\n"


def render_full_md(config, by_area: dict[str, list[dict]]) -> str:
    parts = [HEADER]
    for area in config.areas:
        parts.append(render_section(area.title, by_area.get(area.id, [])))
    return "".join(parts)


def write_indexes(root: Path, config, touched: set[str], by_area: dict[str, list[dict]]) -> None:
    json_path = root / "index.json"
    md_path = root / "INDEX.md"
    if not json_path.is_file() or not md_path.is_file():
        json_path.write_text(render_full_json(config, by_area), encoding="utf-8")
        md_path.write_text(render_full_md(config, by_area), encoding="utf-8")
        return
    text = json_path.read_text(encoding="utf-8")
    md = md_path.read_text(encoding="utf-8")
    titles = {a.id: a.title for a in config.areas}
    for area_id in sorted(touched):
        title = titles[area_id]
        skills = by_area.get(area_id, [])
        text = replace_area_json(text, area_id, area_payload(title, skills))
        md = splice_markdown(md, title, render_section(title, skills))
    json_path.write_text(text, encoding="utf-8")
    md_path.write_text(md, encoding="utf-8")
