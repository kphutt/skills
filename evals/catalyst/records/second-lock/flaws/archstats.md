The plan accepted ecosystem readers inside core and stated that a new language still needs only an extension. [cut: a passage] The project's own words later: https://github.com/archstats/archstats/blob/39f6ec78526b2cc6b2fe750065cbe89d5d5d0429/docs/adr/0025-core-knows-no-ecosystem.md

> "A new language is an extension" was true for parsing and false for everything built on top of it.

Where it could be seen that day: Plan sentence: A new *language* still needs only an extension. At f2e026bceea3656f9120b6917c349db738f390c1, extensions/components/declbased/component_linker.go resolves Go, Python and TypeScript imports itself and extensions/cicd/link.go reads pom.xml and .csproj files.
