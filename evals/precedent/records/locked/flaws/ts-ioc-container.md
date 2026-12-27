The plan let a caller choose whether one member's hooks run in order or all at once. That choice sat on a shared object used for every member of every class. A class with one member that needs order and another that does not could not have both, and the line that lists the hooks did not say which applied.

The project's own words later: https://github.com/IgorBabkin/ts-ioc-container/blob/e700005ac20730f402556c99fa0358317704c8cf/adr/0015-one-hook-per-member.md

> A class with one member whose hooks must be ordered and
>   another whose hooks are independent could not have both.

Where it could be seen that day: "in order, or all at once (`methodStrategy`)" is a setting of the strategy, and "Ordering, awaiting and error reporting are chosen per module, by the caller".
