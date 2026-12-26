Rule 3 treats a hyphen between a Chinese character and a digit as a minus sign. Year ranges, stock changes and glued negative numbers all have that same shape, so the rule gets the common ones wrong to serve the rare one. The plan shows the broken year range itself and accepts it without weighing which reading is more common.

The project's own words later: https://github.com/vinta/pangu.js/blob/b6f66031d7c6e82254595b19dba9433c632d6da2/docs/adr/0015-hyphen-before-digit-reads-as-operator.md

> Frequency decides the default. A negative number glued to CJK is rare in real pages

Where it could be seen that day: Plan: "Sign attachment trades away year ranges and CJK-adjacent arithmetic: `2016年-2018年` renders with `-2018` attached"
