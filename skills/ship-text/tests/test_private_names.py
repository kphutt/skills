"""No name from the user's private list leaves review.py, whatever happens to a step.

The name here is made up. `conftest.py` puts it on the list.
"""

import json

import leaks
import lint
import pytest
import review

NAME = "Zed Quill"
ESCAPED = "Z\\u0065d Quill"  # The same name, as JSON may spell it.
STOP = "a name from your private list"
FINDING = {"question": "claim", "quote": "q", "problem": "p", "suggestion": "s"}
CLAIM = {"quote": "q", "check": "ran it", "saw": "s", "result": "false"}
# What happens after the check for names. None of it may start when a name is there.
LATER = [
    *[(lint, "lint_text"), (lint, "_run"), (leaks, "find")],
    *[(review, name) for name in ("check_rounds_left", "build_prompt", "check", "_write")],
]


@pytest.fixture
def kit(tmp_path, monkeypatch, capsys):
    """A folder with one round prepared and answered, and a second one ready to prepare."""
    monkeypatch.setattr(lint, "lint_text", lambda text: lint.Result([], 1, 0, False))
    kit = Kit(tmp_path, capsys)
    kit.code.mkdir()
    for name in ("draft", "context"):
        kit.put(f"{name}.md", f"A {name}.")
    assert kit.call("prepare") == 0
    kit.put("run/answer-1.json", json.dumps({"findings": [FINDING]}))
    kit.put("run/proof-1.json", json.dumps({"claims": [CLAIM]}))
    return kit


class Kit:
    def __init__(self, tmp, capsys):
        self.tmp, self.capsys, self.code, self.said = tmp, capsys, tmp / "code", ""

    def put(self, name, text):
        (self.tmp / name).write_text(text, encoding="utf-8")

    def decide(self, reason="r"):
        made = {name: {"action": "declined", "reason": reason} for name in ("A-1", "B-1")}
        self.put("run/decisions-1.json", json.dumps(made).replace("\\\\u", "\\u"))

    def call(self, command, n=1, **options):
        run_dir = options.pop("run_dir", self.tmp / "run")
        args = [command, "--run-dir", str(run_dir)]
        if command != "report":
            args += ["--round", str(n)]
        if command == "prepare":
            given = {"draft": self.tmp / "draft.md", "context": self.tmp / "context.md"}
            given |= {"reader": "a user", "code": self.code} | options
            args += [part for name, value in given.items() for part in (f"--{name}", str(value))]
        return self.main(args)

    def main(self, args):
        self.capsys.readouterr()
        try:
            return review.main(args)
        except SystemExit as exc:
            return exc.code
        finally:
            said = self.capsys.readouterr()
            self.said = said.out + said.err

    def files(self):
        found = (path for path in self.tmp.rglob("*") if path.is_file())
        return {path.relative_to(self.tmp).as_posix(): path.read_bytes() for path in found}


def shows(text):
    """Whether any spelling of the name is in the text."""
    return any(part in text.lower() for part in ("zed", "quill", "z\\\\u0065d"))


# Each place a name can come in, the command that reads it, and how to put it there.
PLACES = {
    "draft": ("prepare", 2, lambda k, name: k.put("draft.md", f"One.\nAsk {name}.")),
    "context": ("prepare", 2, lambda k, name: k.put("context.md", f"They know {name}.")),
    "decisions": ("prepare", 2, lambda k, name: k.decide(f"{name} said so")),
    "answer": ("finish", 1, lambda k, name: k.put("run/answer-1.json", reply(FINDING, name))),
    "answer in no shape": ("finish", 1, lambda k, name: k.put("run/answer-1.json", f"Hi {name}")),
    "proof": ("finish", 1, lambda k, name: k.put("run/proof-1.json", reply(CLAIM, name))),
    "final": ("report", 1, lambda k, name: k.put("run/final.md", f"Ask {name}.")),
}


def reply(item, name):
    kind = "findings" if "question" in item else "claims"
    return json.dumps({kind: [item | {"quote": "@"}]}).replace("@", name)


@pytest.mark.parametrize(
    ("place", "name"),
    # Only JSON spells a letter with an escape.
    [(p, NAME) for p in PLACES] + [(p, ESCAPED) for p in ("decisions", "answer", "proof")],
)
def test_a_name_stops_the_command_before_any_later_step(kit, monkeypatch, place, name):
    command, n, plant = PLACES[place]
    if place not in ("answer", "answer in no shape", "proof"):
        assert kit.call("finish") == 1
        kit.decide()
    plant(kit, name)
    before = kit.files()
    for module, step in LATER:
        monkeypatch.setattr(module, step, lambda *args, step=step: pytest.fail(f"{step} ran"))
    assert kit.call(command, n) == 2
    assert STOP in kit.said and not shows(kit.said)
    assert kit.files() == before


@pytest.mark.parametrize("option", ["reader", "draft", "context", "code", "run_dir"])
def test_a_name_in_an_option_stops_the_command(kit, option):
    before = kit.files()
    assert kit.call("prepare", 1, **{option: str(kit.tmp / NAME)}) == 2
    assert kit.said == f"STOPPED: --{option.replace('_', '-')}: {STOP}\n"
    assert kit.files() == before


def test_a_folder_whose_full_path_holds_a_name_stops_the_command(kit, monkeypatch):
    (kit.tmp / NAME).mkdir()
    monkeypatch.chdir(kit.tmp / NAME)
    for option in ("code", "run_dir"):
        assert kit.call("prepare", 1, **{option: "."}) == 2
        assert STOP in kit.said and not shows(kit.said)
    assert list((kit.tmp / NAME).iterdir()) == []


STEPS = [
    *[("prepare", module, step) for module, step in LATER if step != "_run"],
    ("prepare", review, "_text"),
    ("prepare", review.Path, "mkdir"),
    ("prepare", review, "check_options"),
    ("finish", review, "read_review"),
    ("finish", review, "read_proof"),
    ("finish", review, "_write_json"),
    ("finish", review, "summarize"),
    ("report", review, "decisions"),
    ("report", review, "check"),
    ("report", review, "_cell"),
]


@pytest.mark.parametrize(
    "error", [ValueError, OSError, KeyError, lint.CannotCheck, review.BadInput, KeyboardInterrupt]
)
@pytest.mark.parametrize(("command", "module", "step"), STEPS)
def test_a_step_that_fails_with_the_name_in_its_message_prints_none(
    kit, monkeypatch, command, module, step, error
):
    if command == "report":
        kit.call("finish")
        kit.decide()
        kit.put("run/final.md", "A draft.")
    else:
        for name in ("answer", "proof") if command == "prepare" else ():
            (kit.tmp / "run" / f"{name}-1.json").unlink()

    def broken(*args, **kwargs):
        print(f"noise about {NAME}")
        raise error(f"it broke on {NAME}")

    with monkeypatch.context() as patch:
        patch.setattr(module, step, broken)
        code = kit.call(command)
    assert code == 2
    assert kit.said.strip() and not shows(kit.said)
    assert not any(shows(data.decode("utf-8")) for data in kit.files().values())


def test_a_step_that_returns_the_name_writes_and_prints_none(kit, monkeypatch):
    for name in ("answer", "proof"):
        (kit.tmp / "run" / f"{name}-1.json").unlink()
    alert = lint.Alert(1, "ShipText.Bold", f"bold '{NAME}'.")
    monkeypatch.setattr(lint, "lint_text", lambda text: lint.Result([alert], 1, 0, False))
    assert kit.call("prepare") == 2
    assert STOP in kit.said and not shows(kit.said)
    assert not any(shows(data.decode("utf-8")) for data in kit.files().values())


def test_output_that_holds_a_name_is_left_out_whole(kit, monkeypatch):
    monkeypatch.setattr(review, "summarize", lambda record: f"fine\nabout {NAME}")
    assert kit.call("finish") == 2
    assert kit.said == f"STOPPED: this output is left out, because it holds {STOP}\n"


def test_a_name_with_a_backslash_is_known_when_an_error_doubles_it(kit, monkeypatch, private_list):
    private_list.write_text("corp\\zed", encoding="utf-8")
    monkeypatch.setattr(review, "summarize", lambda record: {}["corp\\zed"])
    assert kit.call("finish") == 2
    assert not shows(kit.said)


def test_a_command_it_cannot_read_never_repeats_a_name(kit):
    for args in ([NAME], ["finish", "--round", NAME], ["report", "--run-dir", "x", NAME]):
        assert kit.main(args) == 2
        assert STOP in kit.said and not shows(kit.said)


# The list itself.


@pytest.mark.parametrize(
    ("text", "why"),
    [
        ("re:Zed Quill(", "line 1 of the terms file is not a valid regex"),
        ("Zed Quill # him", "line 1 of the terms file has a # after the term"),
        ("re:(Zed Quill){99999999999}", "the file PUBLIC_READINESS_WORDS names can't be used"),
        ("# none yet", "the file PUBLIC_READINESS_WORDS names holds no terms"),
        (None, "the file PUBLIC_READINESS_WORDS names cannot be read"),
    ],
)
def test_a_list_it_cannot_use_stops_every_command(kit, private_list, text, why):
    private_list.unlink()
    if text:
        private_list.write_text(text, encoding="utf-8")
    before = kit.files()
    for command in ("prepare", "finish", "report"):
        assert kit.call(command) == 2
        assert kit.said.startswith(f"CANNOT CHECK: {why}") and kit.said.count("\n") == 1
        assert not shows(kit.said) and private_list.name not in kit.said
    assert kit.files() == before


def test_with_no_list_set_the_first_line_says_so_and_the_rest_runs(kit, monkeypatch):
    monkeypatch.delenv(leaks.ENV)
    first = "private names were not checked: PUBLIC_READINESS_WORDS is not set"
    assert kit.call("finish") == 1
    assert kit.said.splitlines()[0] == first
    kit.put("draft.md", "Mail ana@mail.zorb.")
    assert kit.call("prepare", 1, run_dir=kit.tmp / "other") == 0
    assert kit.said.splitlines()[0] == first
    assert "line 1: PRIVATE an email address" in kit.said


def test_a_code_folder_that_holds_the_list_is_refused(kit, private_list):
    assert kit.call("prepare", 1, code=private_list.parent, run_dir=kit.tmp / "other") == 2
    assert kit.said == (
        "CANNOT CHECK: the --code folder holds your private list, and a helper could open it\n"
    )


# After a stop.


def test_a_prompt_made_before_the_name_was_listed_is_deleted(kit, private_list):
    for name in ("answer", "proof"):
        (kit.tmp / "run" / f"{name}-1.json").unlink()
    private_list.write_text("A draft", encoding="utf-8")
    assert kit.call("prepare") == 2
    assert kit.said == f"STOPPED: the draft, line 1: {STOP}\n"
    assert [path.name for path in (kit.tmp / "run").iterdir()] == ["draft-1.md"]


@pytest.mark.parametrize("left", ["answer", "proof", "round"])
def test_the_prompt_of_a_round_a_helper_has_seen_is_kept(kit, private_list, left):
    kit.call("finish")
    for name in {"answer", "proof", "round"} - {left}:
        (kit.tmp / "run" / f"{name}-1.json").unlink()
    private_list.write_text("A draft", encoding="utf-8")
    before = kit.files()
    assert kit.call("prepare") == 2
    assert kit.files() == before


def test_every_line_with_a_name_is_given(kit):
    kit.put("draft.md", f"{NAME}\nno\n{NAME.lower()}")
    assert kit.call("prepare") == 2
    assert kit.said == f"STOPPED: the draft, line 1, 3: {STOP}\n"


def test_an_old_draft_with_a_name_does_not_stop_a_clean_one(kit):
    kit.call("finish")
    kit.decide()
    kit.put("run/draft-1.md", f"Ask {NAME}.")
    kit.put("run/final.md", "Ask us.")
    assert kit.call("report") == 0
    assert "changed after round 1" in kit.said
    assert kit.call("prepare", 1, run_dir=kit.tmp / "other") == 0
