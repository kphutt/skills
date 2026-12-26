The plan packs the project as a source archive and then hands it to a tool that must build it again before it can be installed. The plan's own text says the archive "is built and installed" at run time. It never asks whether to build the installable package once and pass that on. The archive also has to be converted to another format and edited to slip extra files in.

The project's own words later: https://github.com/xorq-labs/xorq/blob/b1c79722e860132fb20ba161fdd4874545099a93/docs/adr/0008-wheel-based-packaging-pipeline.md

> This required uv to internally build a wheel from the sdist before installation, adding ~0.8s on cold runs.

Where it could be seen that day: Plan: "The sdist from `--with` is built and installed."
