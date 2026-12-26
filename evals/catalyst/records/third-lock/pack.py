"""Copy everything an eval left behind into one folder to publish, with this PC's own details cut.

    python pack.py <new folder>

A path into the home folder becomes "[cut: a folder on the tester's PC]", and an e-mail address becomes
"[cut: an e-mail address]". Then every file is searched again for the user's name, the PC's
name, keys and the private words listed in the file that PUBLIC_READINESS_WORDS names. One hit and the
new folder is taken away again: a person has to look. It prints how many hits and in
which file, never the text.
"""

import os
import platform
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CUT = "[cut: a folder on the tester's PC]"
CUT_MAIL = "[cut: an e-mail address]"
TAKEN = [
    *("*.py", "*.md", "*.json", "*.jsonl", "tool/*.py", "second/*", "made/**/*", "flaws/*.md"),
    *("answers/**/*", "tries/*", "cut/**/*", "cut-check/**/*", "cut-old/**/*", "worth/*", "found/*"),
    *("outside/*", "judge-replies/*", "judged/*", "uncounted/**/*", "control/**/*", "marks/*.py"),
    "pool/**/*",
]
MAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[a-z]{2,}", re.I)
KEYS = re.compile(r"\b(?:sk-[\w-]{16,}|gh[pousr]_\w{20,}|github_pat_\w{20,}|AKIA[0-9A-Z]{16}|AIza[\w-]{30,})")


def home_paths(home):
    """The home folder as it can be written: C:\\, C:\\\\ inside JSON, C:/, /c/, or with dashes."""
    parts = [re.escape(p) for p in re.split(r"[\\/:]+", str(home)) if p]
    return re.compile(r"(?:[\\/]{0,8})" + r"(?::?[\\/]+|:?-+)".join(parts) + r"(?![\w.])", re.I)


def private_words():
    """None when no list is set, so that the caller has to say so."""
    name = os.environ.get("PUBLIC_READINESS_WORDS")
    if not name:
        return None
    lines = Path(name).read_text(encoding="utf-8").splitlines()
    return [x.strip() for x in lines if x.strip() and not x.lstrip().startswith("#")]


def left(text, names):
    """How many private things are still in this text."""
    word = [re.compile(rf"(?<![^\W_]){re.escape(n)}(?![^\W_])", re.I) for n in names if n]
    return sum(len(p.findall(text)) for p in (*word, KEYS))


def cut(text, paths):
    """The text with home paths and e-mail addresses cut, and how many there were."""
    text, one = paths.subn(lambda _: CUT, text)
    text, two = MAIL.subn(CUT_MAIL, text)
    return text, one + two


def ready(files, home=None, names=None):
    """Files that are fixed must be fit to publish as they are: a cut would break their posted hashes."""
    home = Path(home or Path.home())
    words = private_words() if names is None else names
    if words is None:
        print("PUBLIC_READINESS_WORDS is not set, so private words were not looked for")
    words, bad = [*(words or []), home.name, platform.node()], []
    for p in files:
        text = p.read_text(encoding="utf-8")
        if cut(text, home_paths(home))[1] or left(f"{p.name}\n{text}", words):
            bad.append(p.name)
    if bad:
        raise SystemExit(f"not ready to fix: something private in {', '.join(bad)}")


def pack(to, home=None, names=None):
    to, home = Path(to), Path(home or Path.home())
    if to.exists():
        raise SystemExit(f"{to} is there already")
    words = private_words() if names is None else names
    if words is None:
        raise SystemExit("PUBLIC_READINESS_WORDS is not set, so private words can't be looked for")
    words = [*words, home.name, platform.node()]
    paths, hits, cuts = home_paths(home), {}, 0
    try:
        for p in sorted({p for glob in TAKEN for p in HERE.glob(glob) if p.is_file()}):
            name = p.relative_to(HERE)
            text, n = cut(p.read_text(encoding="utf-8"), paths)
            cuts += n
            if found := left(f"{name.as_posix()}\n{text}", words):
                hits[name.as_posix()] = found
            (to / name).parent.mkdir(parents=True, exist_ok=True)
            (to / name).write_text(text, encoding="utf-8", newline="\n")
    except (OSError, UnicodeDecodeError):
        shutil.rmtree(to, ignore_errors=True)
        raise
    if hits:
        shutil.rmtree(to)
        raise SystemExit(
            "not packed. Private things are left in:\n  " + "\n  ".join(f"{k}: {v}" for k, v in hits.items())
        )
    print(f"packed into {to}; {cuts} things cut")


if __name__ == "__main__":
    pack(*sys.argv[1:2])
