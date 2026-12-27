The plan switched off the tool that let each machine fetch its own updates and relied only on pushing. A machine that is off or unreachable at push time then never gets the change, and nothing reports it. [cut: a passage]

The project's own words later: https://github.com/Industrial/nixos-dotfiles/blob/a4253ad6295f979afbefb4ad3408637acd2f7e91/docs/adr/0002-comin-pull-convergence.md

> Push-only deploy has
> a failure mode that ADR-0001 did not weigh: **a host that is not reachable at
> push time never converges at all, and nothing reports that it hasn't.**

Where it could be seen that day: Plan: "3. **Disable comin** on all hosts while push-deploy is primary."
