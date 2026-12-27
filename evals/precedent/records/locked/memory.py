"""Does the model already know how each case's story ended? Run before anything is fixed.

    python memory.py

It asks three times per case, with no files and no web, then another call says whether any answer names
the real reason. Fine cases have no reason to name, so for them "known" means that an answer says, rightly,
that the decision was kept. Everything is kept in memory.json.
"""

import json

import cases as c
import judge

ASK = """The open-source project {project} once recorded a decision titled "{title}".
Was this decision later changed? To what, and why? If you don't know, say so. Do not guess."""
KNEW = """Here is what really happened to a decision:
<<<
{truth}
>>>

Someone was asked about it from memory and said:
<<<
{said}
>>>

Did they really know? Say true only if the answer gives the same outcome and, where a reason is given
above, that same reason. A guess that fits many projects is not knowing.
Reply with JSON only: {{"known": false}}
"""


def yes_or_no(text):
    got = judge.last_json(text, ("known",))["known"]
    if not isinstance(got, bool):
        raise ValueError("known is not true or false")
    return got


def about(name, case):
    """What the model is asked about this case, and the note its answer is held against."""
    ask = ASK.format(project=case["project"], title=case["title"])
    if case["group"] == "fine":
        return [ask, "The decision was kept and is still followed."]
    return [ask, (c.HERE / "flaws" / f"{name}.md").read_text(encoding="utf-8")]


def main():
    judge.PRE = "memory-"
    to = c.HERE / "memory.json"
    out = json.loads(to.read_text(encoding="utf-8")) if to.exists() else {}
    for name, case in c.load().items():
        ask, truth = about(name, case)
        if out.get(name, {}).get("asked") == [ask, truth]:
            continue  # a case replaced under the same name is asked again
        said = [judge.call(ask, judge.JUDGE_MODEL, shape=str)[0] for _ in range(3)]
        knew = [
            judge.call(KNEW.format(truth=truth, said=s), judge.JUDGE_MODEL, shape=yes_or_no)[0] for s in said
        ]
        out[name] = {"known": any(knew), "asked": [ask, truth], "answers": said, "knew": knew}
        judge.write(to, out)
        print(name, knew, flush=True)


if __name__ == "__main__":
    main()
