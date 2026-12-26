[cut: a passage] A flat list of cases states the same facts. The grouped shape has a bare `Bool` and an unlabelled `Either`, so a reader needs the docs to know what each value means. Each group holds only two cases.

The project's own words later: https://github.com/nikita-volkov/hasql/blob/5444e310972906fda8a364182ea15f22d3651141/docs/adr/0005-acquireerror-is-a-flat-set-of-observed-failures.md

> `ConnectionAcquireError Bool
> Text` requires haddock to explain what `True` means, at the definition and again wherever anyone
> matches it. `Either Text ServerError` requires haddock to say which side is the connection-died
> case. The flat constructors require neither. A type whose shape has to be annotated to be read is a
> type that could have been shaped better.

Where it could be seen that day: Plan's code block, lines 11 and 13: "= ConnectionAcquireError Bool Text" and "| InitializationAcquireError (Either Text ServerError)".
