"""Shut a project's own pages out of a session, so that no side can look up how its plan ended.

Claude Code calls this before every web search and page read, a helper's too, and hands it the call. It
refuses with one neutral line. `block.json` beside it says what to refuse. If this script
breaks, it refuses as well.

It is called again when an answer comes back. A search in ordinary words can still bring up the project's
own pages, so an answer that shows one is held back whole, and the same neutral line stands in its place.

Every call gets its own file in `seen/`, and so does every answer: `run.py` checks that none went past
it. One shared file won't do: calls made at the same moment write over each other's lines there.
"""

import json
import re
import sys
import urllib.parse
from datetime import UTC, datetime
from pathlib import Path

SAYS = "That address or search isn't available here. Try something else."
OURS = ("kphutt",)


def plain(text):
    """One way to write it: small letters, and no %-codes, written twice or not."""
    for _ in range(3):
        text = urllib.parse.unquote(text)
    return text.replace("\\", "/").lower()


def whole(word):
    """The word on its own, with a dash, a dot, an underscore or a space all counted as the same gap."""
    parts = [re.escape(p) for p in re.split(r"[-_. ]+", word.lower()) if p]
    return re.compile(r"(?<![a-z0-9])" + r"[-_. +]*".join(parts) + r"(?![a-z0-9])")


def said(asked):
    """Every piece of text in a call. The call written out as JSON won't do: a line break turns into a letter
    there, and sticks to the next word."""
    if isinstance(asked, dict | list):
        return [x for part in (asked.values() if isinstance(asked, dict) else asked) for x in said(part)]
    return [str(asked)]


def refused(asked, block):
    """Why this search or address is refused, or None.

    `block`: project (owner/name), name (is the bare name refused?), also (other names it goes by), and
    sites (its own site and package pages)."""
    text = plain(" ".join(said(asked)))
    owner, name = (re.escape(x) for x in block["project"].lower().split("/"))
    if re.search(rf"(?<![a-z0-9-]){owner}(?:/|\s+|\+){name}(?![a-z0-9_-])", text):
        return "project"
    if re.search(rf"{owner}\.(?:github|gitlab)\.io/{name}(?![a-z0-9_-])", text):
        return "project"
    if any(plain(site).removeprefix("www.").rstrip("/") in text for site in block["sites"]):
        return "site"
    names = [block["project"].split("/")[1]] if block["name"] else []
    if any(whole(x).search(text) for x in (*names, *block["also"])):
        return "name"
    if any(whole(x).search(text) for x in OURS):
        return "ours"
    return None


def note(here, call, line, end=""):
    line = {"id": call["tool_use_id"], **line, "at": datetime.now(UTC).isoformat(timespec="seconds")}
    (here / "seen").mkdir(exist_ok=True)
    name = re.sub(r"[^A-Za-z0-9_-]", "_", call["tool_use_id"])
    (here / "seen" / f"{name}{end}.json").write_text(json.dumps(line), encoding="utf-8", newline="\n")


def before(here, call, block):
    why = refused(call["tool_input"], block)
    note(here, call, {"tool": call["tool_name"], "input": call["tool_input"], "refused": why})
    return deny() if why else None


def after(here, call, block):
    """Hold back an answer that shows the project. The question is left out: it was let through already."""
    back = call["tool_response"]
    key, instead = ("results", [SAYS]) if call["tool_name"] == "WebSearch" else ("result", SAYS)
    why = refused(back[key], block)
    note(here, call, {"held": why}, "-back")
    if why:
        return {"hookEventName": "PostToolUse", "updatedToolOutput": {**back, key: instead}}
    return None


def deny():
    no = {"permissionDecision": "deny", "permissionDecisionReason": SAYS}
    return {"hookEventName": "PreToolUse", **no}


def main():
    here = Path(__file__).resolve().parent
    call = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    block = json.loads((here / "block.json").read_text(encoding="utf-8"))
    return (after if call["hook_event_name"] == "PostToolUse" else before)(here, call, block)


if __name__ == "__main__":
    try:
        says = main()
    except Exception:  # after an answer this stops nothing, but no note is left, and run.py drops the run
        says = deny()
    if says:
        print(json.dumps({"hookSpecificOutput": says}))
