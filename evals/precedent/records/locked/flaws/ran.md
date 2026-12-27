The plan let each distribution supply a starting guess and then always ran an approximate search from it. For many distributions, the normal one included, that guess is already the exact best fit. [cut: a passage]

The project's own words later: https://github.com/synesenom/ran/blob/058b883d49fb5eb5e75949a625180defedd83bb1/decisions/0016-distribution-fit-powell-and-exact-mle.md

> and Nelder-Mead was then run
>    from that exact point, drifting away from it

Where it could be seen that day: The plan says "(e.g., Normal: `[mean, std]`) override this method" while `fit` always runs the search afterwards. That day `src/dist/normal.js`, about line 73, returned the sample mean and the standard deviation divided by n, which is the exact best fit.
