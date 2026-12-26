The plan asks for commands that can be written briefly with little repetition. The chosen library needs each option described in a decorator and again as a typed argument of the function. Nothing keeps the two in step, so they can drift apart. [cut: a passage]

The project's own words later: https://github.com/easy-as-python/repo-man/blob/c09101a96b6cdae44034248edcf6351cc977cff0/docs/architecture/decisions/0007-use-typer-for-cli-parsing.md

> many frameworks require specifying information about the CLI arguments and the handler function arguments in a redundant way.

Where it could be seen that day: src/repo_man/cli.py in the first commit: @click.option("-k", "--known", is_flag=True, help="List known repository types") above def cli(known: bool, unconfigured: bool, duplicates: bool):. The plan's sentence: "Common validations are abstracted such that they can be supplied in short forms with minimal duplication."
