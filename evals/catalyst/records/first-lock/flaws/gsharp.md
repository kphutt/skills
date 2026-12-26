The plan adds a special word, `extension`, to force one meaning on a form that already means different things depending on who owns the type. It keeps all the old meanings, so the same form now has even more rules. An earlier record in the project had already named the simpler way out: drop the old method meaning, which makes the marker needless. The plan lists that record as related but never weighs this option.

The project's own words later: https://github.com/DavidObando/gsharp/blob/56965088873b33ff07550a428914801ec6c66152/docs/adr/0182-receiver-clause-is-always-extension.md

> It worked, but it reintroduced exactly the
> kind of ambient contextual keyword the language has been retiring
> elsewhere

Where it could be seen that day: Plan: "Add contextual `extension` after `func`:" and "The unmarked form is unchanged:". File that day: docs/adr/0079-restrict-receiver-clauses-to-non-owned-types.md, Open follow-ups: "A future ADR/issue may escalate `GS0314` to an error, at which point the receiver-clause method path for owned types can be removed." Also docs/adr/0161-retire-equals-named-argument-separator.md, which had just retired another spelling.
