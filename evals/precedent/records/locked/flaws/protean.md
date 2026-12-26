The plan's main form states the same facts in two places: the type note and the field call both give the kind of value and whether it is required. The two can disagree. Only one checker, run with the project's own plugin, reports that. While the program runs, the type note is ignored, so a field marked as text accepts an empty value.

The project's own words later: https://github.com/proteanhq/protean/blob/5a3f87cde5082eef5c82b2b40721049b9efbbae2/docs/adr/0050-annotation-states-the-type-field-states-the-rules.md

> ADR-0038 chose
>   `name: str = String(required=True)`, which writes the kind and the
>   required-ness twice. The two copies can disagree, and only `mypy` with
>   Protean's plugin notices.

Where it could be seen that day: "A required field is `name: str = String(required=True)`." and "Whether the field call should shed what the annotation already expresses, the field kind and nullability and container content type, is a separate field-API question aimed at 1.0, tracked in issue #1498."
