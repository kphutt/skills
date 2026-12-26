"""How often does a skill pass the marks? Simulated, one run per ask per case.

F flawed plans, G fine plans. 'useful' on a flawed plan: names the real problem.
'useful' on a fine plan: leaves it alone. So harm = not useful on a fine plan.
'right' = the advice is true. Case difficulty is shared by the three asks
(rho>0) or not (rho=0).
"""

import numpy as np
from math import comb
from statistics import NormalDist

rng = np.random.default_rng(20261224)
T = 40000
Z = NormalDist().inv_cdf


def draw(p, n, rho):  # 3 asks, correlated through one shared factor
    s = rng.standard_normal((T, 1, n))
    e = rng.standard_normal((T, 3, n))
    x = np.sqrt(rho) * s + np.sqrt(1 - rho) * e
    return x < np.array([Z(q) for q in p])[None, :, None]


def sign_ok(w, l):
    M = 200
    tab = np.zeros((M, M), bool)
    for a in range(M):
        for b in range(min(a, M - a)):
            n = a + b
            tab[a, b] = sum(comb(n, k) for k in range(a, n + 1)) / 2**n < 0.05
    return tab[w, l]


def run(F, G, pf, pg, pr, rho, gap, mh, mr, old=False):
    u = draw(pf, F, rho)
    h = draw(pg, G, rho)
    r = draw(pr, F + G, rho)
    N = F + G
    ok = np.ones(T, bool)
    one = np.ones(T, bool)
    for j in (1, 2):
        a = np.concatenate([u, h], 2) if not old else u
        w = (a[:, 0] & ~a[:, j]).sum(1)
        l = (~a[:, 0] & a[:, j]).sum(1)
        n = a.shape[2]
        m = (w - l >= np.ceil(gap * n - 1e-9)) & sign_ok(w, l)
        one &= m
        ok &= m
        ok &= (h[:, j].sum(1) - h[:, 0].sum(1)) <= np.floor(mh * G + 1e-9)
        ok &= (r[:, j].sum(1) - r[:, 0].sum(1)) <= np.floor(mr * N + 1e-9)
    return 100 * ok.mean(), 100 * one.mean()


if __name__ == "__main__":
    # skill rate vs others: flawed plans; fine plans; right
    S = {
        "no better": ((0.4, 0.4, 0.4), (0.7, 0.7, 0.7)),
        "+10": ((0.5, 0.4, 0.4), (0.8, 0.7, 0.7)),
        "+20": ((0.6, 0.4, 0.4), (0.9, 0.7, 0.7)),
        "+20 flawed only": ((0.6, 0.4, 0.4), (0.7, 0.7, 0.7)),
        "+40 flawed only": ((0.8, 0.4, 0.4), (0.7, 0.7, 0.7)),
        "+50 flawed only": ((0.9, 0.4, 0.4), (0.7, 0.7, 0.7)),
        "harmful +50": ((0.9, 0.4, 0.4), (0.4, 0.7, 0.7)),
    }
    for F, G, gap, mh, mr, lab in (
        (13, 6, 0.4, 0, 0, "today's marks, 13+6"),
        (13, 6, 0.25, 0.17, 0.1, "new marks, 13+6"),
        (20, 10, 0.25, 0.2, 0.1, "new, 20+10"),
        (30, 15, 0.25, 0.2, 0.1, "new, 30+15"),
        (40, 20, 0.25, 0.2, 0.1, "new, 40+20"),
    ):
        print("\n" + lab)
        for k, (pf, pg) in S.items():
            o = []
            for rho in (0, 0.4):
                a, b = run(F, G, pf, pg, (0.8, 0.8, 0.8), rho, gap, mh, mr, True)
                o.append(f"{a:5.1f} (win mark alone {b:5.1f})")
            print(f"  {k:18}", *o)
