The plan raised the minimum Python version on calendar dates, even inside one yearly release line, and called that no break. The project promises no breaking changes within a year line. A user on an older Python would get no later release of that year, including support for a newer host-product update. The plan names this cost and accepts it, and the same commit changed DEVELOPMENT.md to say the floors don't follow the year line. The later record says that accepting it was wrong, because it still breaks the promise.

The project's own words later: https://github.com/DHI/mikepluspy/blob/bf4a131573455b5cfaad9db46816b5b780b596c7/adr/0005-python-support-follows-spec-0-by-year-line.md

> That conflicts with the year-line rule in `DEVELOPMENT.md`. A user on Python 3.12 who installed 2026.0.0 would get no later 2026 release, including support for a later MIKE+ 2026 update, without first changing their Python.

Where it could be seen that day: Raising a floor is not a break under the year-line rule in `DEVELOPMENT.md`. Code that already works keeps working: on an older Python, pip and uv install the last MIKE+Py release that still supports it. Floors move with the calendar, not with MIKE+ year lines.
