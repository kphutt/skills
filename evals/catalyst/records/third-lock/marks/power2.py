"""Simpler marks: (1) useful on flawed plans, ahead of BOTH asks by the gap and by a sign test;
(2) harm on fine plans: not more than `mh` above the AVERAGE of the two other asks.
'right' is part of 'useful' and is reported, not a mark of its own."""

from power import *


def run2(F, G, pf, pg, rho, gap, mh):
    u = draw(pf, F, rho)
    h = draw(pg, G, rho)
    ok = np.ones(T, bool)
    for j in (1, 2):
        w = (u[:, 0] & ~u[:, j]).sum(1)
        l = (~u[:, 0] & u[:, j]).sum(1)
        ok &= (w - l >= np.ceil(gap * F - 1e-9)) & sign_ok(w, l)
    win = ok.copy()
    safe = (h[:, 1:].sum(2).mean(1) - h[:, 0].sum(1)) <= mh * G + 1e-9
    return 100 * (win & safe).mean(), 100 * win.mean(), 100 * safe.mean()


S = {
    "no better": ((0.4, 0.4, 0.4), (0.7, 0.7, 0.7)),
    "+20": ((0.6, 0.4, 0.4), (0.7, 0.7, 0.7)),
    "+30": ((0.7, 0.4, 0.4), (0.7, 0.7, 0.7)),
    "+40": ((0.8, 0.4, 0.4), (0.7, 0.7, 0.7)),
    "+50": ((0.9, 0.4, 0.4), (0.7, 0.7, 0.7)),
    "+40, expert ask 50": ((0.85, 0.4, 0.45), (0.7, 0.7, 0.7)),
    "+40 but harms 30 more": ((0.8, 0.4, 0.4), (0.4, 0.7, 0.7)),
    "+40 but harms 40 more": ((0.8, 0.4, 0.4), (0.4, 0.8, 0.8)),
}
# mh is 0.15, the mark in score.py. An earlier copy of this file had 0.2 here, which gave higher rates.
if __name__ == "__main__":
    for F, G, gap, mh in (
        (13, 6, 0.25, 0.15),
        (24, 12, 0.25, 0.15),
        (30, 15, 0.25, 0.15),
        (30, 20, 0.25, 0.15),
        (40, 20, 0.25, 0.15),
        (30, 20, 0.3, 0.15),
        (40, 20, 0.3, 0.15),
    ):
        print(f"\n{F} flawed + {G} fine, gap {gap}, harm margin {mh}: runs {3 * (F + G)}")
        for k, (pf, pg) in S.items():
            print(
                f"  {k:24}",
                " | ".join(
                    "pass %5.1f win %5.1f safe %5.1f" % run2(F, G, pf, pg, rho, gap, mh) for rho in (0, 0.4)
                ),
            )
    print("\n40 + 20, a true lead of 40 where it can be; what lowers the pass rate")

    def pas(pf, pg, flip=0, rho=0):
        m = lambda p: tuple(
            x * (1 - flip) + (1 - x) * flip for x in p
        )  # a judge's mistake turns the final vote around
        return run2(40, 20, m(pf), m(pg), rho, 0.25, 0.15)[0]

    fine = (0.7, 0.7, 0.7)
    for name, pf, flip in (
        ("as in the main table", (0.8, 0.4, 0.4), 0),
        ("5 in 100 votes wrong", (0.8, 0.4, 0.4), 0.05),
        ("10 in 100 votes wrong", (0.8, 0.4, 0.4), 0.1),
        ("others useful on 60", (0.98, 0.6, 0.6), 0),
        ("others useful on 70", (0.98, 0.7, 0.7), 0),
        ("others useful on 80", (0.98, 0.8, 0.8), 0),
    ):
        print(f"  {name:24}", " | ".join("%5.1f" % pas(pf, fine, flip, rho) for rho in (0, 0.4)))
    print("\na skill that truly does more needless change, how often it still meets the harm mark")
    for more in (0, 0.15, 0.3):
        print(
            f"  {more}",
            " | ".join(
                "%5.1f" % run2(40, 20, (0.8, 0.4, 0.4), (0.7 - more, 0.7, 0.7), rho, 0.25, 0.15)[2]
                for rho in (0, 0.4)
            ),
        )
