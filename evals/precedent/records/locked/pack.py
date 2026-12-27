"""Copy everything an eval left behind into one folder to publish, with what shouldn't go out cut.

    python pack.py <new folder>

Every cut leaves the same mark, "[cut: a passage]". A path into the home folder and an e-mail address are cut
alone. In what the runs left behind, a sentence is cut whole when it holds a term from the file that
PUBLIC_READINESS_WORDS names, the user's or the PC's name, or anything that looks like a key. Those files are
named, and a person looks at them before anything is published: the sentences around a cut can give it away.
JSON is read first and cut inside its texts. Then every file is searched again. One hit and the new folder is
taken away again. It prints how many and in which file, never the text.
"""

import json
import os
import platform
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CUT = "[cut: a passage]"
RECORDS = [
    *("answers", "tries", "cut", "cut-check", "cut-old", "worth", "found", "outside"),
    *("outside-found", "judge-replies"),
    *("judged", "leaks", "sources", "uncounted", "skipped.json", "same.json", "dropped.json", "repeats.json"),
    *("outside.json", "gave-up.jsonl", "replies.jsonl", "memory-replies.jsonl", "memory-gave-up.jsonl"),
    *("leaked.json", "leaked-repeats.json"),
]
TAKEN = [
    *("*.py", "*.md", "*.json", "*.jsonl", "tool/*.py", "second/*", "made/**/*", "flaws/*.md"),
    *("answers/**/*", "tries/*", "cut/**/*", "cut-check/**/*", "cut-old/**/*", "worth/*", "found/*"),
    *(
        "outside/*",
        "outside-found/*",
        "judge-replies/*",
        "judged/*",
        "leaks/**/*",
        "sources/**/*",
        "uncounted/**/*",
        "control/**/*",
        "marks/*.py",
    ),
    "pool/**/*",
]
# A line end can be written out as \n, so the n there isn't the start of a word or an address.
START = r"(?:(?<![^\W_])|(?<=\\[nrt])|(?<=%[0-9A-Fa-f]{2})|(?<=\\u[0-9A-Fa-f]{4}))"
MAIL = re.compile(r"(?!(?<=\\)[nrt])[\w.+-]{1,64}(?:@|%40|&#64;)[\w-]+(?:\.[\w-]+)*\.[a-z]{2,}", re.I)
KEYS = re.compile(
    START + r"(?:sk-[\w-]{16,}|gh[pousr]_\w{20,}|github_pat_\w{20,}|A[KS]IA[0-9A-Z]{16}|AIza[\w-]{30,}"
    r"|xox[a-z]-[\w-]{10,}|glpat-[\w-]{16,}|eyJ[\w-]{10,}\.[\w-]{10,}\.[\w-]+|-----BEGIN [A-Z ]*PRIVATE KEY)"
)


def home_paths(home):
    """The home folder as it can be written: C:\\, C:\\\\ inside JSON, C:/, /c/, with dashes, or as %5C."""
    parts = [re.escape(p) for p in re.split(r"[\\/:]+", str(home)) if p]
    return re.compile(
        r"(?:[\\/]{0,8})" + r"(?::?[\\/]+|:?-+|(?::|%3A)?(?:%5C|%2F)+)".join(parts) + r"(?![\w.])", re.I
    )


def private_words():
    """None when no list is set, so that the caller has to say so."""
    name = os.environ.get("PUBLIC_READINESS_WORDS")
    if not name:
        return None
    lines = Path(name).read_text(encoding="utf-8").splitlines()
    return [x.strip() for x in lines if x.strip() and not x.lstrip().startswith("#")]


def look_for(words):
    """One pattern for all of them, the longest first. A space in one can also be any white space
    with up to six signs in it, such as %20, a dot or bold marks, or nothing at all. Each word can end in
    s. What follows the last one can be a digit, or a capital as in ZorbQuillApp."""
    gap = r"(?:['’]?s)?\s*(?:(?:%[0-9A-F]{2}|&nbsp;|\\[nrt]|[^\w\s]|_)\s*){0,6}"
    end = r"(?:(?![^\W\d_])|(?-i:(?<=[a-z])(?=[A-Z])))"
    each = [
        gap.join(map(re.escape, w.split())) for w in sorted(set(words), key=len, reverse=True) if w.strip()
    ]
    return re.compile(rf"{START}(?:{'|'.join(each)})(?:['’]?s)?{end}" if each else r"(?!)", re.I)


def texts(name, text):
    """What a file says: the texts inside it when it is JSON, else the file itself."""
    said = []
    change(name, text, lambda s: said.append(s) or s)
    return "\n".join(said)


def change(name, text, how):
    """The file with `how` done to it. In JSON it is done to each text, so that the file can still be read.
    A file that it changes nothing in stays as it is, to the letter."""

    def inside(x):
        if isinstance(x, str):
            return how(x)
        if isinstance(x, list):
            return [inside(y) for y in x]
        if not isinstance(x, dict):
            return x
        out = {}
        for k, v in x.items():  # two names that are both cut still stand for two things
            cut = new = how(k)
            n = 1
            while new in out:
                n += 1
                new = f"{cut} {n}"
            out[new] = inside(v)
        return out

    def one(part, indent):
        try:
            was = json.loads(part)
        except ValueError:
            return how(part)
        now = inside(was)
        return part if now == was else json.dumps(now, indent=indent, ensure_ascii=False)

    if name.endswith(".jsonl"):
        return "\n".join(one(line, None) for line in text.split("\n"))
    return one(text, 1) if name.endswith(".json") else how(text)


def left(text, names):
    """How many things to cut are still in this text."""
    return len(look_for(names).findall(text)) + len(KEYS.findall(text))


def cut(text, paths):
    """The text with home paths and e-mail addresses cut, and how many there were."""
    text, one = paths.subn(lambda _: CUT, text)
    text, two = MAIL.subn(CUT, text)
    return text, one + two


def cut_words(text, words):
    """The text with each sentence that holds a listed term or a key cut, and how many cuts there were."""
    # A term can run over a line end, so each one's own sentence grows until it holds the whole term.
    spans = [m.span() for find in (look_for(words), KEYS) for m in find.finditer(text)]
    if not spans:
        return text, 0
    ends = [0, *(m.end() for m in re.finditer(r"[.!?][\"')\]*_`]*\s+|\n+|(?:\\[nr])+", text)), len(text)]
    held = []
    for start, stop in sorted(spans):
        a, z = max(e for e in ends if e <= start), min(e for e in ends if e >= stop)
        if held and a <= held[-1][1]:
            held[-1][1] = max(z, held[-1][1])
        else:
            held.append([a, z])
    for a, z in reversed(held):
        space = re.search(r"\s*$", text[a:z])[0]
        text = text[:a] + CUT + space + text[z:]
    return text, len(held)


def ready(files, home=None, names=None):
    """Files that are fixed must be fit to publish as they are: a cut would break their posted hashes."""
    home = Path(home or Path.home())
    words = private_words() if names is None else names
    if words is None:
        raise SystemExit("PUBLIC_READINESS_WORDS is not set, so what must not go out can't be looked for")
    words, bad = [*(words or []), home.name, platform.node()], []
    for p in files:
        text = texts(p.name, p.read_text(encoding="utf-8"))
        if cut(text, home_paths(home))[1] or left(f"{p.name}\n{text}", words):
            bad.append(p.name)
    if bad:
        raise SystemExit(f"not ready to fix: something to cut in {', '.join(bad)}")


def pack(to, home=None, names=None):
    to, home = Path(to), Path(home or Path.home())
    if to.exists():
        raise SystemExit(f"{to} is there already")
    words = private_words() if names is None else names
    if words is None:
        raise SystemExit("PUBLIC_READINESS_WORDS is not set, so what must not go out can't be looked for")
    words = [*words, home.name, platform.node()]
    paths, hits, cuts, look = home_paths(home), {}, 0, {}

    def clear(said):
        nonlocal cuts, chance
        said, n = cut(said, paths)
        cuts += n
        if name.parts[0] in RECORDS:
            said, n = cut_words(said, words)
            chance += n
        return said

    try:
        for p in sorted({p for glob in TAKEN for p in HERE.glob(glob) if p.is_file()}):
            name, chance = p.relative_to(HERE), 0
            text = change(p.name, p.read_text(encoding="utf-8"), clear)
            if chance:
                look[name.as_posix()] = chance
            if found := left(f"{name.as_posix()}\n{texts(p.name, text)}", words):
                hits[name.as_posix()] = found
            (to / name).parent.mkdir(parents=True, exist_ok=True)
            (to / name).write_text(text, encoding="utf-8", errors="backslashreplace", newline="\n")
    except (OSError, ValueError):
        shutil.rmtree(to, ignore_errors=True)
        raise
    if hits:
        shutil.rmtree(to)
        raise SystemExit(
            "not packed. There is still something to cut in:\n  "
            + "\n  ".join(f"{k}: {v}" for k, v in hits.items())
        )
    print(f"packed into {to}; {cuts} things cut")
    if look:
        print("whole sentences were cut in these files. Look at them before you publish:")
        print("\n".join(f"  {k}: {v}" for k, v in look.items()))


if __name__ == "__main__":
    pack(*sys.argv[1:2])
