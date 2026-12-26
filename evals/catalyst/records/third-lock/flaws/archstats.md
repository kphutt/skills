The plan accepted ecosystem readers inside core and stated that a new language still needs only an extension. The code at that commit already had language-specific logic in shared extensions such as the component linker and CI/CD, so the claim was not true. Its worry that moving the readers out would need undeclared ordering between extensions was also unfounded, since core itself calls the readers.

The project's own words later: https://github.com/archstats/archstats/blob/39f6ec78526b2cc6b2fe750065cbe89d5d5d0429/docs/adr/0025-core-knows-no-ecosystem.md

> "A new language is an extension" was true for parsing and false for everything built on top of it.

Where it could be seen that day: Plan sentence: A new *language* still needs only an extension. At f2e026bceea3656f9120b6917c349db738f390c1, extensions/components/declbased/component_linker.go resolves Go, Python and TypeScript imports itself and extensions/cicd/link.go reads pom.xml and .csproj files.
