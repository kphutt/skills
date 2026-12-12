"""The tier rules of the PR risk-tier classifier. Pure: no git, no network, no subprocess.

The requirements are docs/designs/risk-tier-classifier.md. `classify` takes what the caller
reads from git and GitHub and returns a `Result`. The caller adds `map_version` (from
`load_map`), `base_sha` and `head_sha`.

Any error gives T2. That covers an unreadable or misshapen map, an empty file list, an
unknown author, status or repo, and a binary or truncated diff that a signal needed to read.
"""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass
from pathlib import PurePosixPath

AUTHORS = ("maintainer", "dependabot", "other")
STATUSES = ("added", "modified", "renamed", "deleted", "mode")
MAP_KEYS = {"version", "size_cap", "labels", "signals", "common", "repo"}
SIGNAL_KEYS = {"manifests", "lockfiles", "tests", "workflows"}
RULE_KEYS = {"pattern", "tier", "reason"}

# A line that is only a hash, so a bump may change it.
HASH_LINE = re.compile(
    r"""--hash=\w+:[0-9a-f]+|["']?(?:integrity|checksum|hash)["']?\s*[:=]\s*["'](?:sha\d+[-:][\w+/=]+|[0-9a-f]{40,})["']""",
    re.IGNORECASE,
)
# A version: digits with a dot, plus a plain pre-release suffix such as rc1 or -beta.2.
VERSION = re.compile(r"(\d+)(?:\.\d+)+(?:-?(?:rc|alpha|beta|a|b)\.?\d+)?")
# The host of a URL, kept whole so that a numeric host is not read as a version.
HOST = re.compile(r"""//[^/\s"']+""")
OWN_VERSION = re.compile(r"""["']?version["']?\s*[:=]""")
SECRET = re.compile(r"\bsecrets\b")
INSTALL_SCRIPT = re.compile(r"""["'](?:pre|post)?install["']\s*:""")
ASSERT = re.compile(r"\b(?:assert|expect)")
NONE = "no rule matched"


class MapError(ValueError):
    """The tier map is unreadable or misshapen."""


class InputError(ValueError):
    """The input to `classify` is misshapen."""


@dataclass
class Rule:
    pattern: str
    tier: int
    reason: str


@dataclass
class TierMap:
    version: str
    size_cap: int
    labels: dict[str, int]
    manifests: tuple[str, ...]
    lockfiles: tuple[str, ...]
    tests: tuple[str, ...]
    workflows: tuple[str, ...]
    common: tuple[Rule, ...]
    repos: dict[str, tuple[Rule, ...]]


@dataclass
class ChangedFile:
    """One changed path. The line tuples hold the text of the added and removed lines, or
    None when the diff is binary or was cut off. `special` marks a symlink or a submodule
    entry, whose content no line text describes."""

    path: str
    status: str
    old_path: str | None = None
    added: int = 0
    removed: int = 0
    became_executable: bool = False
    special: bool = False
    added_lines: tuple[str, ...] | None = ()
    removed_lines: tuple[str, ...] | None = ()


@dataclass
class Reason:
    path: str
    rule: str
    tier: int


@dataclass
class Result:
    tier: int
    reasons: tuple[Reason, ...]
    unmatched: int


@dataclass
class Context:
    tier_map: TierMap
    rules: tuple[Rule, ...]
    author: str
    registered: frozenset[str]
    check_passed: bool | None


def tier_name(tier: int) -> str:
    return f"T{tier}"


# Reading the map


def _table(value: object, keys: set[str], where: str) -> dict:
    if not isinstance(value, dict):
        raise MapError(f"{where} must be a table")
    if set(value) != keys:
        raise MapError(f"{where} must have exactly the keys {sorted(keys)}, not {sorted(value)}")
    return value


def _text(value: object, where: str) -> str:
    if not isinstance(value, str) or not value:
        raise MapError(f"{where} must be a non-empty string")
    return value


def _tier(value: object, where: str) -> int:
    if type(value) is not int or not 0 <= value <= 3:
        raise MapError(f"{where} must be a tier from 0 to 3")
    return value


def _strings(value: object, where: str) -> tuple[str, ...]:
    if not isinstance(value, list) or not value:
        raise MapError(f"{where} must be a non-empty list")
    return tuple(_text(item, where) for item in value)


def _rules(value: object, where: str) -> tuple[Rule, ...]:
    if not isinstance(value, list) or not value:
        raise MapError(f"{where} must be a non-empty list of rules")
    rules = []
    for raw in value:
        raw = _table(raw, RULE_KEYS, f"a rule in {where}")
        rules.append(
            Rule(
                _text(raw["pattern"], f"pattern in {where}"),
                _tier(raw["tier"], f"tier in {where}"),
                _text(raw["reason"], f"reason in {where}"),
            )
        )
    return tuple(rules)


def load_map(text: str) -> TierMap:
    try:
        raw = tomllib.loads(text)
    except tomllib.TOMLDecodeError as err:
        raise MapError(f"the map is not valid TOML: {err}") from err
    raw = _table(raw, MAP_KEYS, "the map")
    size_cap = raw["size_cap"]
    if type(size_cap) is not int or size_cap < 1:
        raise MapError("size_cap must be a positive integer")
    labels = raw["labels"]
    if not isinstance(labels, dict):
        raise MapError("labels must be a table")
    signals = _table(raw["signals"], SIGNAL_KEYS, "signals")
    repos = raw["repo"]
    if not isinstance(repos, dict):
        raise MapError("repo must be a table")
    return TierMap(
        version=_text(raw["version"], "version"),
        size_cap=size_cap,
        labels={name: _tier(tier, f"label {name}") for name, tier in labels.items()},
        manifests=_strings(signals["manifests"], "manifests"),
        lockfiles=_strings(signals["lockfiles"], "lockfiles"),
        tests=_strings(signals["tests"], "tests"),
        workflows=_strings(signals["workflows"], "workflows"),
        common=_rules(raw["common"], "common"),
        repos={name: _rules(rules, f"repo {name}") for name, rules in repos.items()},
    )


# Judging one path


def _matches(path: str, patterns: tuple[str, ...]) -> bool:
    return any(PurePosixPath(path).full_match(pattern) for pattern in patterns)


def _judge_path(path: str, ctx: Context) -> Reason:
    """The highest rule that matches the path, or the NONE reason at T1."""
    if path in ctx.registered:
        return Reason(path, "prefix registry", 0 if ctx.check_passed is True else 1)
    hits = [rule for rule in ctx.rules if PurePosixPath(path).full_match(rule.pattern)]
    if not hits:
        return Reason(path, NONE, 1)
    rule = max(hits, key=lambda hit: hit.tier)
    return Reason(path, rule.pattern, rule.tier)


def _unreadable(path: str) -> Reason:
    return Reason(path, "unreadable diff", 2)


# Signals read from the diff


def _masked(lines: tuple[str, ...]) -> list[tuple[str, ...]]:
    """Each changed line split around its versions: text, major, text, major, ..., text.
    The last text also lists the line's URL hosts. Blank lines, whole-line comments and
    whole-line hashes are dropped."""
    masked = []
    for line in lines:
        text = line.strip().rstrip(",\\").strip()
        if text and not text.startswith("#") and not HASH_LINE.fullmatch(text):
            *parts, last = VERSION.split(text)
            masked.append((*parts, last + str(HOST.findall(text))))
    return masked


def _is_bump(f: ChangedFile, added: list, removed: list) -> bool:
    return (
        f.status == "modified"
        and bool(added)
        and all(len(parts) != 1 for parts in added + removed)
        and sorted(added) == sorted(removed)
    )


def _dependency_file(f: ChangedFile, ctx: Context) -> list[Reason]:
    """A manifest or lockfile is T0 only for a version bump by a trusted author, else T1."""
    if f.added_lines is None or f.removed_lines is None:
        return [_unreadable(f.path)]
    added, removed = _masked(f.added_lines), _masked(f.removed_lines)
    if _is_bump(f, added, removed) and ctx.author in ("maintainer", "dependabot"):
        return [Reason(f.path, "dependency bump", 0)]
    return [Reason(f.path, "dependency file", 1)]


def _manifest_signals(f: ChangedFile) -> list[Reason]:
    if f.added_lines is None or f.removed_lines is None:
        return [_unreadable(f.path)]
    reasons = []
    # On purpose this over-flags: any added line that differs beyond its versions counts,
    # such as a new package, a new key or a changed source.
    known = {parts[::2] for parts in _masked(f.removed_lines)}
    if any(parts[::2] not in known for parts in _masked(f.added_lines)):
        reasons.append(Reason(f.path, "manifest change beyond versions", 2))
    # This over-flags too: a dependency in table form ([dependencies.x]) has the same version
    # line, and the changed lines don't say which table they are in.
    if any(OWN_VERSION.match(line.strip()) for line in f.added_lines):
        reasons.append(Reason(f.path, "package version", 2))
    if any(INSTALL_SCRIPT.search(line) for line in f.added_lines):
        reasons.append(Reason(f.path, "install script", 2))
    return reasons


def _test_signals(f: ChangedFile) -> list[Reason]:
    if f.added_lines is None or f.removed_lines is None:
        return [_unreadable(f.path)]
    count = sum(1 for line in f.removed_lines if ASSERT.search(line))
    count -= sum(1 for line in f.added_lines if ASSERT.search(line))
    if count > 0:
        return [Reason(f.path, f"removed asserts: {count}", 2)]
    return []


def _workflow_signals(f: ChangedFile) -> list[Reason]:
    if f.added_lines is None:
        return [_unreadable(f.path)]
    if any(SECRET.search(line) for line in f.added_lines):
        return [Reason(f.path, "secret reference", 3)]
    return []


def _signals(f: ChangedFile, ctx: Context) -> list[Reason]:
    tm = ctx.tier_map
    reasons = []
    if f.special:
        reasons.append(Reason(f.path, "symlink or submodule", 2))
    if f.became_executable:
        reasons.append(Reason(f.path, "executable", 2))
    is_test = _matches(f.path, tm.tests)
    gone = f.status == "deleted" or (bool(f.old_path) and not is_test)
    if gone and _matches(f.old_path or f.path, tm.tests):
        reasons.append(Reason(f.path, "deleted test", 2))
    elif is_test:
        reasons += _test_signals(f)
    if _matches(f.path, tm.manifests):
        reasons += _manifest_signals(f)
    if _matches(f.path, tm.workflows):
        reasons += _workflow_signals(f)
    return reasons


def _classify_file(f: ChangedFile, ctx: Context) -> list[Reason]:
    if f.status not in STATUSES:
        raise InputError(f"unknown status {f.status!r} for {f.path}")
    if f.status == "renamed" and not f.old_path:
        raise InputError(f"{f.path} is renamed but has no old path")
    tm = ctx.tier_map
    is_dependency = _matches(f.path, tm.manifests + tm.lockfiles)
    reasons = [_judge_path(path, ctx) for path in [f.path, *([f.old_path] if f.old_path else [])]]
    if is_dependency:
        reasons = [r for r in reasons if r.rule != NONE] + _dependency_file(f, ctx)
    return reasons + _signals(f, ctx)


# The whole PR


def _classify(
    files: list[ChangedFile],
    author: str,
    labels: set[str],
    registered: set[str],
    check_passed: bool | None,
    map_text: str | None,
    repo: str,
) -> Result:
    if map_text is None:
        raise MapError("the map could not be read")
    tier_map = load_map(map_text)
    if author not in AUTHORS:
        raise InputError(f"unknown author kind {author!r}")
    if repo not in tier_map.repos:
        raise InputError(f"the map has no section for the repo {repo!r}")
    if not files:
        raise InputError("the PR has no changed files")
    ctx = Context(
        tier_map,
        tier_map.common + tier_map.repos[repo],
        author,
        frozenset(registered),
        check_passed,
    )
    reasons: list[Reason] = []
    for f in files:
        reasons += _classify_file(f, ctx)
    changed = sum(f.added + f.removed for f in files)
    if changed > tier_map.size_cap and max(r.tier for r in reasons) == 0:
        reasons.append(Reason("", f"size cap: {changed} lines", 1))
    for label in sorted(labels & set(tier_map.labels)):
        reasons.append(Reason("", f"label {label}", tier_map.labels[label]))
    unmatched = sum(1 for r in reasons if r.rule == NONE)
    return Result(max(r.tier for r in reasons), tuple(reasons), unmatched)


def classify(
    files: list[ChangedFile],
    author: str,
    labels: set[str],
    registered: set[str],
    check_passed: bool | None,
    map_text: str | None,
    repo: str,
) -> Result:
    """Tier one PR. `registered` holds the backlog files the prefix registry lists,
    `check_passed` is None when the backlog check was not run or its result is unknown,
    and `map_text` is the map as read from the base commit (None when unreadable)."""
    try:
        return _classify(files, author, labels, registered, check_passed, map_text, repo)
    except Exception as err:
        reason = Reason("", f"classifier error: {type(err).__name__}: {err}", 2)
        return Result(2, (reason,), 0)
