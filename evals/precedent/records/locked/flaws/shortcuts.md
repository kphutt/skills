The plan started the proxy at logon with whatever upstream address the last manual start had saved. When the network changes, that address is wrong and requests fail. The user must then notice and run the start command by hand. [cut: a passage]

The project's own words later: https://github.com/xxthunder/shortcuts/blob/9d1b89f98ba5cd6c8af0c6568b47b11a73a5c298/docs/architecture/adr/0008-px-takes-the-upstream-from-windows.md

> It was rejected because the pinned upstream goes stale when the network changes, and the user must run `start` again.

Where it could be seen that day: "px starts at logon with an outdated `px.ini`, and requests fail until the user runs `start`. This cost is accepted."
