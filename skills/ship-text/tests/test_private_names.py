"""No name from the user's private list leaves review.py, whatever happens to a step.

The name here is made up. `conftest.py` puts it on the list.
"""

import json
from pathlib import Path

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
WHERE = {
    "draft": "the draft, line 2",
    "context": "the context file, line 1",
    "decisions": "decisions-1.json, line 1",
    "answer": "answer-1.json, line 1",
    "answer in no shape": "answer-1.json, line 1",
    "proof": "proof-1.json, line 1",
    "final": "final.md, line 1",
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
    where, end = WHERE[place], ""
    if name == ESCAPED:
        where, end = where.removesuffix(", line 1"), ", written with an escape"
    assert kit.said == f"STOPPED: {where}: {STOP}{end}\n"
    assert kit.files() == before


@pytest.mark.parametrize("option", ["reader", "draft", "context", "code", "run_dir"])
def test_a_name_in_an_option_stops_the_command(kit, option):
    before = kit.files()
    assert kit.call("prepare", 1, **{option: str(kit.tmp / NAME)}) == 2
    hint = "" if option == "reader" else ". Use a path that doesn't have one"
    assert kit.said == f"STOPPED: --{option.replace('_', '-')}: {STOP}{hint}\n"
    assert kit.files() == before


def test_a_folder_whose_full_path_holds_a_name_stops_the_command(kit, monkeypatch):
    (kit.tmp / NAME).mkdir()
    monkeypatch.chdir(kit.tmp / NAME)
    for option in ("code", "run_dir"):
        assert kit.call("prepare", 1, **{option: "."}) == 2
        assert STOP in kit.said and not shows(kit.said)
    assert list((kit.tmp / NAME).iterdir()) == []


def test_only_the_folders_are_checked_by_their_full_path(kit, monkeypatch):
    (kit.tmp / NAME).mkdir()
    monkeypatch.chdir(kit.tmp / NAME)
    kit.put(f"{NAME}/plain.md", "A draft.")
    given = {"draft": "plain.md", "context": "plain.md", "reader": "us"}
    assert kit.call("prepare", 1, run_dir=kit.tmp / "other", **given) == 0
    assert kit.call("finish") == 1


def test_a_name_at_the_end_of_an_option_is_found(kit):
    assert kit.call("prepare", 1, reader=f"a user such as {NAME}") == 2
    assert kit.said == f"STOPPED: --reader: {STOP}\n"


STEPS = [
    *[("prepare", module, step) for module, step in LATER if step != "_run"],
    ("prepare", review, "_text"),
    ("prepare", review.Path, "mkdir"),
    ("prepare", review, "check_options"),
    ("finish", review, "read_review"),
    ("finish", review, "read_proof"),
    ("finish", review, "_write"),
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


def test_an_interrupted_command_says_so(kit, monkeypatch):
    def broken(record):
        raise KeyboardInterrupt

    monkeypatch.setattr(review, "summarize", broken)
    assert kit.call("finish") == 2
    assert kit.said == "CANNOT CHECK: interrupted\n"


def test_a_crash_gives_the_line_of_the_script_that_failed(kit, monkeypatch):
    def broken(text):
        raise KeyError(NAME)

    monkeypatch.setattr(lint, "lint_text", broken)
    assert kit.call("prepare", 1, run_dir=kit.tmp / "other") == 2
    source = Path(review.__file__).read_text(encoding="utf-8").splitlines()
    line = 1 + source.index("    result = lint.lint_text(text)")
    assert kit.said == f"CANNOT CHECK: KeyError at line {line} of review.py\n"


def test_no_file_is_written_with_a_name(kit, monkeypatch):
    monkeypatch.setattr(review, "names", leaks.load_terms())
    with pytest.raises(review.Listed, match="^new.md, line 1: "):
        review._write(kit.tmp / "new.md", f"Ask {NAME}.")
    assert not (kit.tmp / "new.md").exists()


def test_a_lint_message_with_the_name_stops_the_report(kit, monkeypatch):
    kit.call("finish")
    kit.decide()
    kit.put("run/final.md", "A draft.")
    alert = lint.Alert(1, "ShipText.Bold", f"bold '{NAME}'.")
    monkeypatch.setattr(lint, "lint_text", lambda text: lint.Result([alert], 1, 0, False))
    assert kit.call("report") == 2
    assert kit.said == f"STOPPED: final.md, near line 1: {STOP}\n"


def test_a_step_that_returns_the_name_writes_and_prints_none(kit, monkeypatch):
    for name in ("answer", "proof"):
        (kit.tmp / "run" / f"{name}-1.json").unlink()
    alert = lint.Alert(1, "ShipText.Bold", f"bold '{NAME}'.")
    monkeypatch.setattr(lint, "lint_text", lambda text: lint.Result([alert], 1, 0, False))
    before = kit.files()
    assert kit.call("prepare") == 2
    assert kit.said == f"STOPPED: the draft, near line 1: {STOP}\n"
    prompts = {"run/prompt-1.md", "run/proof-1.md"}
    assert kit.files() == {name: data for name, data in before.items() if name not in prompts}
    assert not any(shows(data.decode("utf-8")) for data in kit.files().values())


def test_a_name_in_the_script_s_own_words_stops_before_any_file_is_written(kit, private_list):
    private_list.write_text("two ways", encoding="utf-8")
    assert kit.call("prepare", 1, run_dir=kit.tmp / "other") == 2
    assert kit.said.startswith("STOPPED: prompt-1.md, line ")
    assert not (kit.tmp / "other").exists()


def test_output_that_holds_a_name_is_left_out_whole(kit, monkeypatch):
    monkeypatch.setattr(review, "summarize", lambda record: f"fine\nabout {NAME}")
    assert kit.call("finish") == 2
    assert kit.said == f"STOPPED: this output is left out, because it holds {STOP}\n"


def test_a_name_with_a_backslash_is_known_when_an_error_doubles_it(kit, monkeypatch, private_list):
    private_list.write_text("corp\\zed", encoding="utf-8")

    def broken(record):
        raise OSError(2, "No such file", "corp\\zed")

    monkeypatch.setattr(review, "summarize", broken)
    assert kit.call("finish") == 2
    assert STOP in kit.said and not shows(kit.said)


def test_a_name_that_starts_with_two_backslashes_is_known(kit, monkeypatch, private_list):
    private_list.write_text("\\\\zed-share", encoding="utf-8")
    monkeypatch.setattr(review, "summarize", lambda record: "see \\\\zed-share")
    assert kit.call("finish") == 2
    assert kit.said == f"STOPPED: this output is left out, because it holds {STOP}\n"


def test_a_name_with_both_quote_marks_is_known_when_an_error_escapes_one(kit, private_list):
    private_list.write_text("Zed 'Z\" Quill", encoding="utf-8")
    assert kit.main(["finish", "--run-dir", "x", "--round", "Zed 'Z\" Quill"]) == 2
    assert STOP in kit.said and not shows(kit.said)


def test_a_name_with_slashes_is_found_in_a_code_folder(kit, private_list):
    private_list.write_text("corp/zed", encoding="utf-8")
    assert kit.call("prepare", 1, code=kit.tmp / "corp" / "zed") == 2
    assert kit.said.startswith("STOPPED: --code: ")


HIDDEN = {
    "a key": '{"Z\\u0065d Quill": 1}',
    "the first of two equal keys": '{"findings": ["Z\\u0065d Quill"], "findings": []}',
    "text beside half an emoji": '{"findings": ["Z\\u0065d Quill \\ud83d"]}',
    "a list": '["Z\\u0065d Quill"]',
    "a fence": '```json\n["Z\\u0065d Quill"]\n```',
    "a line break": '{"findings": ["Zed\\nQuill"]}',
    "two spaces": '{"findings": ["Zed  Quill"]}',
}


@pytest.mark.parametrize("text", HIDDEN.values(), ids=HIDDEN)
def test_a_name_hidden_in_a_reply_stops_it(kit, text):
    kit.put("run/answer-1.json", text)
    before = kit.files()
    assert kit.call("finish") == 2
    assert kit.said.startswith("STOPPED: answer-1.json") and not shows(kit.said)
    assert kit.files() == before


@pytest.mark.parametrize("pattern", ["re:^Zorb", "re:zorb$"])
def test_a_pattern_for_the_start_or_end_of_a_line_is_found_in_a_reply(kit, private_list, pattern):
    private_list.write_text(pattern, encoding="utf-8")
    kit.put("run/answer-1.json", reply(FINDING, "x zorb\\nZorb y"))
    before = kit.files()
    assert kit.call("finish") == 2
    assert kit.said == f"STOPPED: answer-1.json: {STOP}, written with an escape\n"
    assert kit.files() == before


def test_the_round_cap_is_told_without_the_path_of_a_folder_with_a_name(kit):
    kit.put("run/answer-1.json", json.dumps({"findings": []}))
    for name in ("old", NAME):
        (kit.tmp / name).mkdir()
        for file in ("draft-1.md", "answer-1.json"):
            kit.put(f"{name}/{file}", (kit.tmp / "run" / file).read_text(encoding="utf-8"))
    assert kit.call("prepare", 1, run_dir=kit.tmp / "new") == 2
    assert kit.said.startswith("CANNOT CHECK: this draft already had 3 round(s)")
    shown = f"{kit.tmp / 'old'}, {kit.tmp / 'run'}, 1 beside this one with {STOP} in the path."
    assert f"Earlier rounds: {shown} Stop" in kit.said and not shows(kit.said)


@pytest.mark.parametrize("gap", ["  ", "\t", "\u00a0"])
def test_a_name_with_another_gap_in_it_is_found(kit, gap):
    kit.put("draft.md", f"One.\nAsk Zed{gap}Quill.")
    assert kit.call("prepare") == 2
    assert kit.said == f"STOPPED: the draft, line 2: {STOP}\n"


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


def test_a_list_saved_as_utf_16_is_refused(kit, private_list):
    private_list.write_bytes(NAME.encode("utf-16-le"))
    assert kit.call("finish") == 2
    assert kit.said == (
        "CANNOT CHECK: the file PUBLIC_READINESS_WORDS names is not UTF-8. Save it as UTF-8\n"
    )


def test_a_list_given_with_a_tilde_is_known_to_be_in_the_code_folder(
    kit, monkeypatch, private_list
):
    for home in ("HOME", "USERPROFILE"):
        monkeypatch.setenv(home, str(private_list.parent))
    monkeypatch.setenv(leaks.ENV, f"~/{private_list.name}")
    assert kit.call("prepare", 1, code=private_list.parent, run_dir=kit.tmp / "other") == 2
    assert "holds your private list" in kit.said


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
    left = sorted(path.name for path in (kit.tmp / "run").iterdir())
    assert left == ["draft-1.md", "prepared-1.json"]
    # A helper that already had the prompt can still answer, and the round can be finished.
    kit.put("run/answer-1.json", json.dumps({"findings": []}))
    kit.put("run/proof-1.json", json.dumps({"claims": [CLAIM | {"result": "true"}]}))
    private_list.write_text(NAME, encoding="utf-8")
    assert kit.call("finish") == 0


def test_a_prompt_that_cannot_be_deleted_is_named(kit):
    for name in ("answer", "proof"):
        (kit.tmp / "run" / f"{name}-1.json").unlink()
    (kit.tmp / "run/prompt-1.md").unlink()
    (kit.tmp / "run/prompt-1.md").mkdir()
    kit.put("draft.md", NAME)
    assert kit.call("prepare") == 2
    assert kit.said == (
        f"STOPPED: the draft, line 1: {STOP}. Delete prompt-1.md, and don't send it\n"
    )
    assert not (kit.tmp / "run/proof-1.md").exists()
    (kit.tmp / "run/proof-1.md").mkdir()
    assert kit.call("prepare") == 2
    assert "Delete prompt-1.md and proof-1.md, and" in kit.said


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
    kit.put("run/answer-1.json", json.dumps({"findings": [FINDING | {"quote": NAME}]}))
    assert kit.call("prepare", 1, run_dir=kit.tmp / "other") == 0


def test_a_round_can_be_finished_without_a_reply_that_keeps_naming_someone(kit):
    kit.put("run/answer-1.json", reply(FINDING, NAME))
    assert kit.call("finish") == 2 and kit.said.startswith("STOPPED: answer-1.json")
    (kit.tmp / "run/answer-1.json").unlink()
    kit.call("finish")
    assert "NOT FULLY REVIEWED" in kit.said
    assert (kit.tmp / "run/round-1.json").exists()


def test_a_name_listed_later_can_be_taken_out_of_a_finished_round(kit, private_list):
    kit.call("finish")
    kit.decide()
    kit.put("run/final.md", "Ask us.")
    record = kit.tmp / "run/round-1.json"
    before = record.read_text(encoding="utf-8")
    kit.put("run/round-1.json", before.replace("{", '{"note": "' + NAME + '", ', 1))
    assert kit.call("report") == 2 and kit.said.startswith("STOPPED: round-1.json")
    kit.put("run/round-1.json", before)
    assert kit.call("report") == 0


def test_a_name_split_over_two_lines_of_the_draft_can_be_taken_out_in_the_last_round(kit):
    # The README's row for a helper's reply: a new run folder would be over the cap here.
    kit.put("run/answer-1.json", json.dumps({"findings": []}))
    for name in ("old", "older"):
        (kit.tmp / name).mkdir()
        for file in ("draft-1.md", "answer-1.json"):
            kit.put(f"{name}/{file}", (kit.tmp / "run" / file).read_text(encoding="utf-8"))
    kit.put("run/answer-1.json", reply(FINDING, "Zed\\nQuill"))
    assert kit.call("finish") == 2 and kit.said.startswith("STOPPED: answer-1.json")
    assert kit.call("prepare", 1, run_dir=kit.tmp / "new") == 2
    assert kit.said.startswith("CANNOT CHECK: this draft already had 3 round(s)")
    for name in ("answer", "proof"):
        (kit.tmp / "run" / f"{name}-1.json").unlink()
    assert kit.call("prepare") == 0
