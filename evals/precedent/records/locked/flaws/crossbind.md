The plan gave users one module per C++ header file, so they had to know which header declares each name. The packages were meant for people who only want a library and do not build it. The split doesn't make loading smaller, because the plan ships one addon per family and that loads whole.

The project's own words later: https://github.com/crossbind/crossbind/blob/b2670a3cedc96d9c87935b6a929e8526f9896cfd/docs/adr/0014-ready-made-node-packages.md

> **One module per header** (`<package>/<header>.h`). Rejected because: a user of a standalone package
>   should not need to know which header declares a name, and the addon loads whole either way.

Where it could be seen that day: Plan: "one module per header (`<package>/<header>.h`) with its types." The plan's Context says the packages are for "A Node.js user who only wants a library", and its Decision ships one addon per family and platform.
