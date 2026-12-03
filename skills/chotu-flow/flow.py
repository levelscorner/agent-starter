"""chotu-flow helper: which stage an issue is in, whether a PR's gates are present, a change's path by size.

Standard library only, Python 3.11+. The stage and size tables are read from SKILL.md next to this
file, so the skill text is their one home.

  python3 flow.py stage issue.json          # gh issue view N --json number,title,body,labels,state
  python3 flow.py gates pr.json [--owner-yes "words, date"]
                                            # gh pr view N --json number,url,headRefOid,labels,files,body,comments,statusCheckRollup
  python3 flow.py claim issue.json open-issues.json [...] --agent "Claude Code (session)"
                                            # before work: is it free, and does any claimed job touch the same files?
  python3 flow.py release issue.json --agent "Claude Code (session)" [--status "draft ready"]
                                            # on finish: Working now back to none, the status updated
  python3 flow.py size tiny --touches money
  python3 flow.py lessons                   # every lesson in LESSONS.md has a home in a skill
  python3 flow.py guard                     # before writing anything: is this repo's origin under guard.org?
  python3 flow.py sync --root <docs repo> --area <area id, or none> --kind <kind> --said '"the words"' \
      [--issue-json issue.json] [--six-months yes|no] [--duplicate <where you read it>]
                                            # "sync karo": the guard, log-talk's sort, then the point's route;
                                            # --duplicate: already recorded in other words, so nothing is written
"""
import argparse
import importlib.util
import json
import posixpath
import re
import sys
from datetime import datetime
from pathlib import Path

sys.dont_write_bytecode = True  # no __pycache__ beside a synced skill
sys.path.insert(0, str(Path(__file__).resolve().parent))
import flowconf  # noqa: E402
import flowguard  # noqa: E402
import flowlinks  # noqa: E402

SKILL_MD = flowconf.HERE / "SKILL.md"
NEVER_TINY = {"money", "safety", "security", "personal-data", "privacy"}


def table(heading):
    """Rows of the first Markdown table under '## <heading>' in SKILL.md, as lists of cells."""
    text = SKILL_MD.read_text(encoding="utf-8")
    m = re.search(rf"^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not m:
        sys.exit(f"error: SKILL.md has no '## {heading}' section")
    rows = [ln.strip().strip("|").split("|") for ln in m.group(1).splitlines() if ln.startswith("|")]
    return [[c.strip() for c in r] for r in rows[2:]]  # skip header and divider


def stages():
    out = {}
    for cells in table("The stages"):
        num, name = cells[0].split(" ", 1)
        skill = re.search(r"`([^`]+)`", cells[1]).group(1)
        out[int(num)] = {"name": name, "skill": skill, "gate": cells[3]}
    return out


# ---------- stage ----------

STAGE_RE = re.compile(r"\*\*Stage:\*\*\s*(\d)\s+([A-Za-z]+)((?:\s*·\s*[^·*]+?)?)\s*(?:·\s*\*\*|$)", re.M)


def parse_stage(body):
    m = STAGE_RE.search(top_line(body))
    if not m:
        return None
    status = m.group(3).strip().lstrip("·").strip().lower()
    return int(m.group(1)), m.group(2), status


def top_line(body):
    return next((ln for ln in body.splitlines() if "**Stage:**" in ln), "")


def field(line, name):
    m = re.search(rf"\*\*{re.escape(name)}:\*\*\s*(.*?)\s*(?= · \*\*|$)", line)
    return m.group(1).strip() if m else None


def set_field(line, name, value):
    if field(line, name) is not None:
        return re.sub(rf"(\*\*{re.escape(name)}:\*\*\s*)(.*?)(\s*)(?= · \*\*|$)",
                      lambda m: m.group(1) + value, line, count=1)
    after_stage = line.find(" · **", line.find("**Stage:**") + 10)
    if after_stage < 0:
        return f"{line} · **{name}:** {value}"
    return f"{line[:after_stage]} · **{name}:** {value}{line[after_stage:]}"


def stage_num(line):
    parsed = parse_stage(line)
    return parsed[0] if parsed else "?"


def set_status(line, status):
    m = re.search(r"(\*\*Stage:\*\*\s*\d\s+[A-Za-z]+)((?:\s*·\s*[^·*]+?)?)(?=\s*·\s*\*\*|\s*$)", line)
    if not m:
        return line
    return line[:m.start(2)] + f" · {status}" + line[m.end(2):]


def holder(working):
    """The agent in a Working now value, without its trailing 'since <date>'.

    The split is the last 'since' that is followed by a date, so a session name
    that itself contains the word still matches the claim.
    """
    text = working.strip()
    dated = re.match(r"^(.*)\s+since\s+\d{4}-\d{2}-\d{2}\b", text, re.I)
    if dated and dated.group(1).strip():
        return dated.group(1).strip()
    return re.split(r"\s+since\s+", text, maxsplit=1)[0].strip()


NOW_RE = re.compile(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2} \S+")


def check_now(now):
    if not NOW_RE.fullmatch(now.strip()):
        sys.exit(f"error: --now is '<YYYY-MM-DD HH:MM> <zone>', for example '2026-12-01 10:30 IST'; got '{now}'")
    return now.strip()


def check_agent(me):
    if not re.fullmatch(r".+ \([^()]+\)", me.strip()):
        sys.exit(f"error: --agent is '<agent> (<session>)', for example 'Claude Code (ticket9)'; got '{me}'")
    return me.strip()


def is_free(working):
    return working is None or working.lower() in {"", "none", "nobody"}


def skill_label(name):
    if flowconf.sibling_skill(name):
        return name
    return f"{name} (not installed: do its row of the stage table in chotu-flow by hand)"


def cmd_stage(args, conf):
    issue = json.loads(Path(args.issue).read_text(encoding="utf-8"))
    body = issue.get("body", "")
    labels = {lab["name"] for lab in issue.get("labels", [])}
    table_ = stages()
    print(f"issue: #{issue.get('number')} {issue.get('title', '')}")
    parsed = parse_stage(body)
    if not parsed:
        print("stage: none (the body has no stage block)")
        print("next: add the stage block as the body's first line (see chotu-flow), choosing the stage with the size table")
        return 1
    num, name, status = parsed
    kind = "ticket" if "## Parent" in body else "spec" if "## Problem Statement" in body else "other"
    working = field(top_line(body), "Working now")
    print(f"stage: {num} {name}")
    print(f"status: {status or 'in progress'}")
    print(f"kind: {kind}")
    print(f"working now: {'none' if is_free(working) else working}")
    if issue.get("state", "OPEN").upper() == "CLOSED":
        print("waits on: nobody")
        print("next: none, the issue is closed; a new change starts again at stage 0")
        return 0
    if conf["labels"]["waiting_on_owner"] in labels or status.startswith("waiting on the owner"):
        print("waits on: the owner")
        print(f"next: send the issue link to {conf['owner']['channel']}, nothing more; the gate is: {table_[num]['gate']}")
        return 0
    if status == "blocked":
        print("waits on: its blockers")
        print("next: read each blocker at its current head; build a draft only if git merge-tree shows no conflict")
        return 0
    if status == "draft ready":
        print("waits on: the gates")
        print("next: run the gates check on its PR (chotu-flow); the owner merges")
        return 0
    target = num + 1 if status == "ready" and num < 6 else num
    row = table_[target]
    print("waits on: nobody")
    print(f"next: stage {target} {row['name']}, after the claim check (flow.py claim)")
    print(f"skill: {skill_label(row['skill'])}")
    print(f"gate: {row['gate']}")
    return 0


# ---------- claim and release ----------

def norm_path(p):
    """A repo-relative path: lower case, `.` and `..` resolved, no trailing folder mark.

    `.`, `/` and a path that leaves the repo mean the whole repo (an empty string),
    so a claim of one of those overlaps every other claim.
    """
    raw = re.sub(r"^\./", "", p.strip().replace("\\", "/"))
    # A trailing /* or /** means the folder. A star glued to a name (chotu*) stays a pattern.
    folder = re.sub(r"(?:/\*\*|/\*|/)+$", "", raw)
    if folder in {"", ".", "/"}:
        return ""
    folder = posixpath.normpath(folder)
    if folder in {"", ".", "/"} or folder == ".." or folder.startswith("../") or posixpath.isabs(folder):
        return ""
    return folder.lower()


def touches(line):
    """Backticked paths in the Touches: field, the items named without a path, and refused globs."""
    value = field(line, "Touches") or ""
    paths, by_hand, globs = [], [], []
    for item in re.split(r",\s*(?![^()]*\))", value):
        spans = re.findall(r"`([^`]+)`", item)
        if not spans and item.strip():
            by_hand.append(item.strip())
        for s in spans:
            p = norm_path(s)
            if re.search(r"[*?\[]", p):
                globs.append(s.strip())
            else:
                paths.append((p, s.strip().rstrip("/*")))
    return paths, by_hand, globs


def overlaps(a, b):
    if a == "" or b == "":
        return True
    return a == b or a.startswith(b + "/") or b.startswith(a + "/")


def overlaps_glob(path, pattern):
    """A pattern locks its fixed prefix.

    `skills/*/flow.py` covers everything under skills/. A star in the middle of a
    segment (`skills/chotu-*/flow.py`, `skills/chotu*`) covers any continuation of
    that prefix, so the lock is not limited to a directory boundary.
    """
    raw = pattern.strip().replace("\\", "/")
    head = re.split(r"[*?\[\]]", raw, maxsplit=1)[0]
    if not head.strip("./"):
        return True
    prefix = norm_path(head)
    if prefix == "":
        return True
    if head.endswith("/"):
        return overlaps(path, prefix)
    return path == prefix or path.startswith(prefix)


def issue_ref(issue):
    url = issue.get("url", "")
    m = re.match(r"https://github\.com/([^/]+/[^/]+)/issues/(\d+)", url)
    return f"{m.group(1)}#{m.group(2)}" if m else f"#{issue.get('number')}"


def load_issues(paths):
    out = []
    for p in paths:
        data = json.loads(Path(p).read_text(encoding="utf-8"))
        out += data if isinstance(data, list) else [data]
    return out


def cmd_claim(args, conf):
    issue = load_issues([args.issue])[0]
    line = top_line(issue.get("body", ""))
    me, problems = check_agent(args.agent), []
    # one form for every agent: date, time and zone, since agents run in different zones
    now = check_now(args.now or datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %Z"))
    print(f"issue: {issue_ref(issue)} {issue.get('title', '')}")
    if not line:
        print("BLOCK: the body has no stage block; add it first (chotu-flow)")
        return 1
    working = field(line, "Working now")
    if not is_free(working) and holder(working) != me:
        problems.append(f"claimed by {working}. Leave it and its files alone until it says done. "
                        f"To take it over, ask on the issue and through {conf['owner']['channel']}; "
                        "only the owner's yes, quoted in the takeover comment, frees it")
    mine, by_hand, globs = touches(line)
    for g in globs:
        problems.append(f"Touches path '{g}' uses a pattern; name the file or folder instead (a trailing * means the folder)")
    if not mine and not globs:
        problems.append("no Touches: paths in the top block; add the files and folders this job will change, in backticks")
    for other in load_issues(args.open_issues):
        same = other.get("number") == issue.get("number") and (
            not other.get("url") or not issue.get("url") or other["url"] == issue["url"])
        if same or other.get("state", "OPEN").upper() == "CLOSED":
            continue
        oline = top_line(other.get("body", ""))
        owner = field(oline, "Working now")
        if is_free(owner) or holder(owner) == me:
            continue
        theirs, _, their_globs = touches(oline)
        hits = {raw for a, _ in mine for b, raw in theirs if overlaps(a, b)}
        for a, _ in mine:
            for g in their_globs:
                if overlaps_glob(a, g):
                    hits.add(g.strip())
        hits = sorted(hits)
        if hits:
            problems.append(f"{issue_ref(other)} is claimed by {owner} and touches {', '.join(hits)}; wait for its done")
    for item in by_hand:
        print(f"check by hand: Touches names \"{item}\" without a path")
    if problems:
        for p in problems:
            print(f"- {p}")
        print(f"BLOCK: {len(problems)} problem{'s' if len(problems) > 1 else ''}")
        return 1
    if not is_free(working):
        print(f"ALLOW: already yours ({working})")
        return 0
    print("ALLOW: free, and no claimed job touches the same paths")
    print(f"top line: {set_field(line, 'Working now', f'{me} since {now}')}")
    print(f"comment: {me} · stage {stage_num(line)} · claimed")
    print("then: assign yourself, write the top line into the body, post the comment, all before the first change")
    return 0


def cmd_release(args, conf):
    issue = load_issues([args.issue])[0]
    line = top_line(issue.get("body", ""))
    me = check_agent(args.agent)
    working = field(line, "Working now")
    print(f"issue: {issue_ref(issue)} {issue.get('title', '')}")
    if is_free(working):
        print("note: Working now already says none")
    elif holder(working) != me:
        print(f"BLOCK: claimed by {working}, not by {me}; only that agent, or the owner, releases it")
        return 1
    new = set_field(line, "Working now", "none")
    if args.status:
        new = set_status(new, args.status)
    print(f"top line: {new}")
    print(f"comment: {me} · stage {stage_num(line)} · done")
    print("then: write the top line into the body and post the comment in the same step")
    return 0


# ---------- gates ----------

SHA = r"([0-9a-f]{7,40})"
MERGE_FLAGS = {"--squash", "--merge", "--rebase"}


def gates_owner(conf):
    return conf["owner"]["channel"]


def allowed_author(comment, conf):
    """A review, breaker or proof comment counts only from owner.logins. The repo is public."""
    login = str((comment.get("author") or {}).get("login") or "")
    return login in set(conf["owner"].get("logins") or [])


def at_head(sha, head):
    return bool(sha) and len(sha) >= 7 and head.lower().startswith(sha.lower())


def first_line(body):
    return body.strip().splitlines()[0] if body.strip() else ""


def _review_of(body):
    """A review line, its head and its decision.

    Accepted shapes: `Reviewer: <name> · head <sha>`, `Reviewer: <name> (head <sha>)`,
    or `Reviewer: <name>` with `Head:` or `Head reviewed:` on its own line.
    The decision is `**Decision:**`, `Decision:` or `Verdict:`.
    """
    m = re.match(r"Reviewer:\s*(.+)$", first_line(body), re.I)
    if not m:
        return None
    rest = m.group(1).strip()
    hm = re.search(rf"(?:·\s*head|(?:^|\s)\(\s*head)\s+`?{SHA}", rest, re.I)
    if hm:
        sha = hm.group(1)
        name = rest[:hm.start()].strip(" ·")
    else:
        sha = None
        name = re.sub(r"\s*·\s*$", "", rest).strip()
    if not sha:
        h = re.search(rf"^(?:Head reviewed|Head):\s*`?{SHA}", body, re.I | re.M)
        sha = h.group(1) if h else None
    d = re.search(r"^(?:\*\*)?(?:Decision|Verdict):(?:\*\*)?\s*(.+)$", body, re.I | re.M)
    decision = d.group(1).strip() if d else ""
    return name, sha, decision


def _not_bare(bot, decision):
    if not decision.lower().startswith("approve"):
        word = decision.split()[0].lower() if decision else "none written"
        return f"{bot} did not approve (decision: {word})"
    if not re.fullmatch(r"approved?\.?", decision.strip(), re.I):
        return (f"{bot}'s approval carries a condition or a scope (\"{decision[:70]}\"); only a bare "
                "'approve' counts: ask for one, or the owner decides")
    return None


def signed_review(comments, head, conf, claude_only=False):
    """The last review from each allowed reviewer at this head. Any objection blocks.

    With claude_only, only a Reviewer line that names Claude counts. A breaker round
    never stands in for that review.
    """
    latest = {}
    for c in comments:
        if not allowed_author(c, conf):
            continue
        found = _review_of(c["body"])
        if not found or (claude_only and "claude" not in found[0].lower()):
            continue
        latest[found[0]] = found[1:]
    if not latest:
        if claude_only:
            return False, ('no "Reviewer: <Claude agent> (<session>) · head <sha>" comment (the code-review skill); '
                           "it comes in addition to the breaker rounds, and a breaker round never counts as it")
        return False, 'no "Reviewer: <bot> · head <sha>" comment'
    current, stale = [], []
    for bot, (sha, decision) in latest.items():
        if at_head(sha, head):
            current.append((bot, sha, decision))
        else:
            stale.append((bot, sha))
    problems = [p for bot, _, decision in current if (p := _not_bare(bot, decision))]
    if problems:
        return False, "; ".join(problems)
    if not current:
        bot, sha = stale[0]
        return False, f"{bot}'s review is at head {sha or '(none named)'}, not the current head"
    bot, sha, _ = current[-1]
    if len(current) == 1:
        return True, f"{bot}, head {sha}, approve"
    names = ", ".join(name for name, _, _ in current)
    return True, f"{names}, head {sha}, approve"


def breaker_rounds(comments, head, rounds_max, conf):
    """'pass', 'owner' (the cap is reached and a finding is still open) or 'missing'."""
    rounds = []
    for c in comments:
        if not allowed_author(c, conf):
            continue
        m = re.match(rf"Breaker:\s*([^·]+?)\s*·\s*(?:round|run)\s+(\d+)[^·]*·\s*head\s+`?{SHA}", first_line(c["body"]), re.I)
        if m:
            clean = bool(re.search(r"\*\*Severity:\*\*\s*(none|S4)\b", c["body"], re.I))
            rounds.append((int(m.group(2)), m.group(1), m.group(3), clean))
    if not rounds:
        return "missing", "no breaker round yet; post a break request on the PR"
    top = max(r[0] for r in rounds)
    last = [r for r in rounds if r[0] == top]
    if all(at_head(r[2], head) and r[3] for r in last):
        return "pass", f"round {top} clean at this head"
    if top >= rounds_max:
        return "owner", f"round {top} findings are still open; the owner decides"
    return "missing", f"round {top} is not clean at this head; round {top + 1} at the current head"


def proof_run(comments, head, conf):
    found = None
    for c in comments:
        if not allowed_author(c, conf):
            continue
        m = re.match(rf"Proof run:\s*([^·]+?)\s*·\s*head\s+`?{SHA}`?\s*·\s*(pass|fail)", first_line(c["body"]), re.I)
        if m:
            found = m.groups()
    if not found:
        return False, 'no "Proof run: sandbox · head <sha> · pass" comment'
    where, sha, result = found
    if not at_head(sha, head):
        return False, f"the proof run is at head {sha}, not the current head"
    if result.lower() != "pass":
        return False, f"the proof run at head {sha} failed"
    return True, f"{where}, head {sha}, pass"


def ci(rollup, required, needed):
    if not rollup:
        return (not required), "no CI checks ran" if required else "no CI checks (not required)"
    bad, names = [], []
    for chk in rollup:
        name = chk.get("name") or chk.get("context") or "?"
        names.append(name)
        result = (chk.get("conclusion") or chk.get("state") or chk.get("status") or "").upper()
        if result not in {"SUCCESS", "NEUTRAL", "SKIPPED"}:
            bad.append(f"{name} {result.lower() or 'pending'}")
    if bad:
        return False, "; ".join(bad)
    missing = [n for n in needed if n not in names]
    if missing:
        return False, "missing " + ", ".join(missing)
    return True, f"{len(rollup)} check{'s' if len(rollup) > 1 else ''} passed"


def is_docs_only(pr, conf):
    paths = [f["path"] for f in pr.get("files", [])]
    g = conf["gates"]
    texts, images, dirs = tuple(g["docs_files"]), tuple(g["image_files"]), tuple(g["image_dirs"])

    def is_doc(p):
        if p.startswith((".github/", "scripts/", "tools/")):
            return False
        return p.lower().endswith(texts) or (p.lower().endswith(images) and ("" in dirs or p.startswith(dirs)))
    code = [p for p in paths if not is_doc(p)]
    labelled = conf["labels"]["docs_only"] in {lab["name"] for lab in pr.get("labels", [])}
    return (labelled or bool(paths)) and not code, code


def cmd_gates(args, conf):
    note = flowconf.config_note()
    if note:
        print(note)
    pr = json.loads(Path(args.pr).read_text(encoding="utf-8"))
    head, comments = pr["headRefOid"], pr.get("comments", [])
    docs_only, code = is_docs_only(pr, conf)
    gates_conf = conf["gates"]
    print(f"pr: #{pr['number']} {'docs-only' if docs_only else 'code'}, head {head}")
    if not docs_only and conf["labels"]["docs_only"] in {lab["name"] for lab in pr.get("labels", [])}:
        print(f"note: labelled docs-only but changes {code[0]}; the code gates apply")
    found_label = conf["labels"].get("breaker_found", "breaker:found")
    label_names = {lab["name"] for lab in pr.get("labels", [])}
    owner_decision = None
    if docs_only:  # no breaker or decision-check round on a docs PR: the signed review and CI
        checks = [("signed review", signed_review(comments, head, conf))]
    else:
        areas = re.search(r"^\s*`?areas:`?\s*\S.*$", pr.get("body", ""), re.M | re.I)
        why = "code PRs carry 'areas: <umbrella>/<area> (<sections>)' or 'areas: none'; invalidates: is for docs PRs"
        status, why_rounds = breaker_rounds(comments, head, gates_conf["break_rounds_max"], conf)
        if status == "owner":
            owner_decision = why_rounds
        checks = [("breaker rounds", (status == "pass" or status == "owner", why_rounds)),
                  ("Claude review", signed_review(comments, head, conf, claude_only=True)),
                  ("proof run", proof_run(comments, head, conf)),
                  ("areas line", (bool(areas), areas.group(0).strip() if areas else why))]
    if found_label in label_names:
        checks.append(("breaker label", (False, f"label {found_label} is still on the PR")))
    rollup, local = pr.get("statusCheckRollup", []), (args.local_check or "").strip()
    if not rollup and local:
        checks.append(("CI", (True, f"no CI in this repo; its own check ran: {local}")))
    else:
        checks.append(("CI", ci(rollup, gates_conf["ci_required"], gates_conf.get("ci_checks") or [])))
    yes = (args.owner_yes or "").strip()
    paths = [f["path"] for f in pr.get("files", [])]
    rule_files = [p for p in paths if p in gates_conf["owner_yes_paths"]]
    if yes:
        checks.append(("owner's yes", (True, f'"{yes}"')))
    elif docs_only or gates_conf["owner_yes"] or rule_files:
        why = (f"it changes {rule_files[0]}, which always needs it; " if rule_files else
               "only the owner merges a docs PR, after his yes; " if docs_only else "")
        checks.append(("owner's yes", (False, f"{why}ask through {gates_owner(conf)}, then quote the words with --owner-yes")))
    else:
        checks.append(("owner's yes", (True, "not asked for on a code PR, as gates.owner_yes = false; the owner still merges")))
    flags = gates_conf.get("merge_flags", "--squash")
    if flags not in MERGE_FLAGS:
        checks.append(("merge flags", (False, "gates.merge_flags is --squash, --merge or --rebase")))
    missing = 0
    for name, (ok, why) in checks:
        print(f"- {name}: {'present' if ok else 'MISSING'} ({why})")
        missing += not ok
    if missing:
        print(f"BLOCK: {missing} gate{'s' if missing > 1 else ''} missing")
        return 1
    if owner_decision:
        print(f"OWNER DECISION: {owner_decision}")
        return 1
    repo = re.sub(r"^https://github\.com/([^/]+/[^/]+)/pull/\d+$", r"\1", pr.get("url", ""))
    repo_flag = f" --repo {repo}" if repo and repo != pr.get("url") else ""
    print("ALLOW: every gate present")
    print(f"the owner merges: gh pr merge {pr['number']}{repo_flag} {flags} --match-head-commit {head}")
    return 0


# ---------- size ----------

def cmd_size(args, conf):
    rows = {r[0].lower(): r for r in table("Size: which path")}
    size = args.size.lower()
    if size not in rows:
        sys.exit(f"error: size must be one of {', '.join(rows)}")
    touches = {t.strip().lower() for t in (args.touches or "").split(",") if t.strip()}
    risky = sorted(touches & NEVER_TINY)
    if size == "tiny" and risky:
        print(f"size: small (asked tiny, but it touches {', '.join(risky)}; these are never tiny)")
        size = "small"
    else:
        print(f"size: {size}")
    print(f"path: {rows[size][2]}")
    return 0


# ---------- lessons ----------

LESSON_RE = re.compile(r'^- \*\*(L\d+)\*\*.*?→\s*`([a-z0-9-]+)`:\s*"([^"]+)"', re.M)


def cmd_lessons(args, conf):
    text = (flowconf.HERE / "LESSONS.md").read_text(encoding="utf-8")
    lines = [ln for ln in text.splitlines() if re.match(r"^- \*\*L\d+\*\*", ln)]
    problems = []
    for ln in lines:
        m = LESSON_RE.match(ln)
        if not m:
            problems.append(f"{ln[:12]}...: no home (→ `skill`: \"phrase\")")
            continue
        lid, skill, phrase = m.groups()
        folder = flowconf.sibling_skill(skill)
        if not folder:
            problems.append(f"{lid}: skill {skill} is not installed")
        elif phrase.lower() not in (folder / "SKILL.md").read_text(encoding="utf-8").lower():
            problems.append(f'{lid}: {skill}/SKILL.md does not say "{phrase}"')
    print(f"lessons: {len(lines)}, with a home: {len(lines) - len(problems)}")
    for p in problems:
        print(f"- {p}")
    return 1 if problems or not lines else 0


# ---------- guard and sync karo ----------

def cmd_guard(args, conf):
    ok, line = flowguard.check(conf)
    print(line)
    return 0 if ok else 1


def sibling_script(skill, name):
    """A sibling skill's script as a module, or None when that skill is not installed."""
    folder = flowconf.sibling_skill(skill)
    path = folder / f"{name}.py" if folder else None
    if not path or not path.is_file():
        return None
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# route: (what it writes, what follows, its report line after the route's name)
ROUTES = {
    "research": ("a research note (house rules section 10) at {folder}/research/<YYYY-MM-DD>-<slug>.md, in one docs PR",
                 "{summary}{log}", "{issue} · {pr}"),
    "decision": ("a ruling (house rules section 2) or a facts entry, in the owner's exact words, linking the issue, "
                 "in one docs PR", "{log}", "{issue} · {pr} · RUL-<nn>"),
    "work": ("a spec issue made from the issue (house rules section 3), with to-spec or area-spec",
             "tickets (house rules section 4), with to-tickets or area-tickets, once the owner approves the spec; "
             "then {log}", "{issue} · spec [#<spec>](https://github.com/<owner>/<repo>/issues/<spec>)"),
    "knowledge": ("a comment on the issue: the comment line, the words as said in quotes, then why they last in one line",
                  "{log}", "{comment}"),
}


def talk_issue(args, docs):
    """(issue link, comment link, the issue line) for the talk's issue, or for the one still to open."""
    if not args.issue_json:
        num, url = "<issue>", f"https://github.com/{docs}/issues/<issue>"
        return f"[#{num}]({url})", f"[#{num}]({url}#issuecomment-<id>)", None
    url = json.loads(Path(args.issue_json).read_text(encoding="utf-8"))["url"]
    try:
        kind, link = flowlinks.parse(url, docs)
    except ValueError as e:
        sys.exit(f"error: --issue-json: {e}")
    if kind != "issue":
        sys.exit("error: --issue-json: the talk lives in an issue, not a pull request")
    return link, f"[#{url.rsplit('/', 1)[-1]}]({url}#issuecomment-<id>)", f"issue: {link}, the talk's issue"


DUPLICATE_FORMS = ("{areas}/<umbrella>/<area>/README.md, the issue's URL (a comment's URL for one comment), "
                   "#<n> for an issue in the docs repo, or RUL-<nn>")
COMMENT_URL = re.compile(r"^(https://github\.com/[\w.-]+/[\w.-]+/issues/(\d+))#issuecomment-\d+$")


def recorded_at(where, root, conf):
    """Where the agent read a point already recorded in other words, as the duplicate check words it (--duplicate).

    talk.py's sort finds only the same words, so a point the agent finds by reading is named here; it must be an
    area page, an issue or a ruling, and a page or ruling must exist, so no point is dropped on a wrong claim."""
    text, paths = where.strip(), conf["paths"]
    if m := COMMENT_URL.match(text):
        return f"in a comment on [#{m.group(2)}]({text})"
    try:
        kind, link = flowlinks.parse(text, conf["repos"]["docs"])
    except ValueError as e:
        if re.match(r"(#|https?://|RUL-)", text, re.I):
            sys.exit(f"error: --duplicate: {e}")
        kind, link = None, None
    if kind == "issue":
        return f"in {link}"
    if kind == "pr":
        sys.exit("error: --duplicate: a pull request is not where a point is recorded; "
                 "pass the area page, the issue or the ruling it changed")
    if kind == "ruling":
        folder = Path(root) / paths["rulings"]
        files = sorted(p.name for p in folder.glob(f"{link}*.md") if re.fullmatch(rf"{link}(-.+)?\.md", p.name))
        if not files:
            sys.exit(f"error: --duplicate: no {link} file in {paths['rulings']}; pass the ruling you read the point in")
        if len(files) > 1:
            sys.exit(f"error: --duplicate: {len(files)} files hold {link} in {paths['rulings']} ({', '.join(files)}); "
                     "fix the numbers first")
        return f"in the ruling {link} ({paths['rulings']}/{files[0]})"
    areas = (Path(root) / paths["areas"]).resolve()
    page = (Path(root) / text).resolve()
    if page.name == "README.md" and page.is_file() and areas in page.parents:
        return f"on the area page {page.relative_to(Path(root).resolve()).as_posix()}"
    sys.exit(f"error: --duplicate: '{text}' is not an area page in the docs repo; "
             f"pass {DUPLICATE_FORMS.format(areas=paths['areas'])}")


def cmd_sync(args, conf):
    ok, line = flowguard.check(conf)
    print(line)
    if not ok:
        return 1
    talk = sibling_script("log-talk", "talk")
    if talk is None:
        print("log-talk is not installed: sort by hand (house rules section 1), then route with section 14")
        return 1
    if args.kind not in talk.KINDS:
        sys.exit(f"error: --kind is one of {', '.join(talk.KINDS)}")
    paths, docs = conf["paths"], conf["repos"]["docs"]
    no_area = args.area in ("none", paths["no_home"])
    area = paths["no_home"] if args.area == "none" else args.area
    if args.duplicate is not None:  # found by reading, in other words: bucket 4, linked, never copied
        where = recorded_at(args.duplicate, args.root, conf)
        bucket, why, found, check = "none", ": already recorded", True, f"found {where}"
    else:
        bucket, why, found, check = talk.sort(argparse.Namespace(**{**vars(args), "area": area}), conf)
    print("\n".join(talk.sort_lines(bucket, why, check)))
    route = "chit-chat" if bucket == "none" else "research" if args.kind == "research" else bucket
    print(f"route: {route}")
    if route == "chit-chat":
        print("write: nothing, and no log line" + ("; link to it instead of copying it" if found else ""))
        print("report: chit-chat · nothing written" + (f"; already recorded {check[len('found '):]}" if found else ""))
        return 0
    issue, comment, issue_line = talk_issue(args, docs)
    body = "the 3-line summary" if route == "research" else "the talk's summary"
    print(issue_line or f"issue: none yet: open one in {docs} first, its body {body}")
    write, then, report = ROUTES[route]
    fill = {"folder": f"{paths['areas']}/{paths['research_no_home'] if no_area else area}",
            "summary": "the 3-line summary as a comment on the issue; then " if issue_line else "",
            "log": f"the log line with --area {area} --bucket {bucket}", "issue": issue, "comment": comment,
            "pr": f"[PR #<pr>](https://github.com/{docs}/pull/<pr>)"}
    print(f"write: {write.format(**fill)}")
    print(f"then: {then.format(**fill)}")
    print(f"report: {route} · {report.format(**fill)}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", help="path to the docs repo's flow.toml")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("stage"); s.add_argument("issue")
    g = sub.add_parser("gates"); g.add_argument("pr"); g.add_argument("--owner-yes")
    g.add_argument("--local-check", help="in a repo with no CI: the check you ran and its result")
    c = sub.add_parser("claim"); c.add_argument("issue"); c.add_argument("open_issues", nargs="*")
    c.add_argument("--agent", required=True); c.add_argument("--now", help="'<YYYY-MM-DD HH:MM> <zone>' for 'since' (default: now, with the local zone)")
    r = sub.add_parser("release"); r.add_argument("issue"); r.add_argument("--agent", required=True)
    r.add_argument("--status", help="the status the top line takes now, for example 'draft ready'")
    z = sub.add_parser("size"); z.add_argument("size"); z.add_argument("--touches")
    sub.add_parser("lessons")
    sub.add_parser("guard")
    y = sub.add_parser("sync"); y.add_argument("--root", default=".")
    y.add_argument("--area", required=True, help="the point's area, from talk.py area, or none")
    y.add_argument("--kind", required=True, help="a talk.py sort kind, or research for a point to look up first")
    y.add_argument("--said", required=True, help="the point's words, as said")
    y.add_argument("--issue-json", help="the talk's issue, if it has one: gh issue view N --json number,url,body,comments")
    y.add_argument("--six-months", choices=["yes", "no"], help='with --kind unsure: "will someone need this in 6 months?"')
    y.add_argument("--duplicate", metavar="WHERE",
                   help="you read the point already recorded, in other words: the area page's path, the issue's URL "
                        "(a comment's URL for one comment), #<n>, or RUL-<nn>; nothing is written")
    args = ap.parse_args(argv)
    conf = flowconf.load(args.config, getattr(args, "root", None))
    return {"stage": cmd_stage, "gates": cmd_gates, "claim": cmd_claim, "release": cmd_release,
            "size": cmd_size, "lessons": cmd_lessons, "guard": cmd_guard, "sync": cmd_sync}[args.cmd](args, conf)


if __name__ == "__main__":
    sys.exit(main())
