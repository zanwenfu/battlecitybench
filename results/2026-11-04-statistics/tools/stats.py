"""Small statistics library for the study (standard library only, so it runs in the repository's .venv).

Every resampling function takes a seed; the results are deterministic."""
import collections
import math
import random
from math import comb


# --- clustering by map ------------------------------------------------------------------------------------------
def by_map(rows: list[dict], value) -> dict[int, list[float]]:
    out = collections.defaultdict(list)
    for r in rows:
        out[r["map"]].append(value(r))
    return dict(out)


def paired_by_map(a: list[dict], b: list[dict], value) -> dict[int, list[float]]:
    """Per map, the per-game differences value(a) - value(b) over the same (map, variation) games."""
    bk = {(r["map"], r["variation"]): r for r in b}
    out = collections.defaultdict(list)
    for r in a:
        out[r["map"]].append(value(r) - value(bk[(r["map"], r["variation"])]))
    assert sum(len(v) for v in out.values()) == len(b) == len(a)
    return dict(out)


def mean_of(groups: dict[int, list[float]]) -> float:
    return sum(sum(v) for v in groups.values()) / sum(len(v) for v in groups.values())


def cluster_boot(groups: dict[int, list[float]], boot: int = 10_000, seed: int = 0) -> tuple[float, float]:
    """95% percentile interval of the per-game mean, resampling maps (each with all its games)."""
    maps = sorted(groups)
    sums = [sum(groups[m]) for m in maps]
    ns = [len(groups[m]) for m in maps]
    rng = random.Random(seed)
    k = len(maps)
    means = []
    for _ in range(boot):
        idx = [rng.randrange(k) for _ in range(k)]
        means.append(sum(sums[i] for i in idx) / sum(ns[i] for i in idx))
    means.sort()
    return means[int(0.025 * boot)], means[int(0.975 * boot) - 1]


def game_boot(values: list[float], boot: int = 10_000, seed: int = 0) -> tuple[float, float]:
    """The paper's current interval: resample games as if independent (same as make_tables.paired)."""
    rng = random.Random(seed)
    means = sorted(sum(rng.choice(values) for _ in values) / len(values) for _ in range(boot))
    return means[int(0.025 * boot)], means[int(0.975 * boot) - 1]


def signflip(groups: dict[int, list[float]], scale: float = 1.0) -> float:
    """Exact two-sided paired permutation test with the map as the unit: under the null each map's summed
    difference is equally likely to have either sign. The statistic is the total difference; the exact null
    distribution comes from convolving the maps (values rounded to integers after multiplying by `scale`)."""
    d = [round(sum(v) * scale) for v in groups.values()]
    d = [abs(x) for x in d if x != 0]
    t = abs(round(sum(sum(v) for v in groups.values()) * scale))
    dist = {0: 1}
    for x in d:
        nxt = collections.defaultdict(int)
        for s, c in dist.items():
            nxt[s + x] += c
            nxt[s - x] += c
        dist = nxt
    total = 2 ** len(d)
    return sum(c for s, c in dist.items() if abs(s) >= t) / total


def min_signflip_p(groups: dict[int, list[float]]) -> float:
    """The smallest p-value the map-level sign-flip test could give with this many maps that differ."""
    return 2 / 2 ** sum(1 for v in groups.values() if sum(v) != 0) if groups else 1.0


def binom_two_sided(k: int, n: int) -> float:
    """Exact two-sided sign/binomial test, p = 0.5 (doubling the smaller tail)."""
    if n == 0:
        return 1.0
    lo = min(k, n - k)
    return min(1.0, 2 * sum(comb(n, i) for i in range(lo + 1)) / 2 ** n)


def mcnemar(a: list[dict], b: list[dict], value) -> tuple[float, int, int]:
    """Exact McNemar on games: (p, a better, b better), for a 0/1 value."""
    bk = {(r["map"], r["variation"]): r for r in b}
    better = sum(value(r) > value(bk[(r["map"], r["variation"])]) for r in a)
    worse = sum(value(r) < value(bk[(r["map"], r["variation"])]) for r in a)
    return binom_two_sided(better, better + worse), better, worse


def holm(ps: list[float]) -> list[float]:
    """Holm step-down adjusted p-values, in the input order."""
    m = len(ps)
    order = sorted(range(m), key=lambda i: ps[i])
    adj = [0.0] * m
    run = 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (m - rank) * ps[i]))
        adj[i] = run
    return adj


def icc(groups: dict[int, list[float]]) -> float | None:
    """One-way ANOVA intraclass correlation (balanced clusters)."""
    k = len(next(iter(groups.values())))
    assert all(len(v) == k for v in groups.values())
    m = len(groups)
    grand = sum(sum(v) for v in groups.values()) / (m * k)
    msb = k * sum((sum(v) / k - grand) ** 2 for v in groups.values()) / (m - 1)
    msw = sum((x - sum(v) / k) ** 2 for v in groups.values() for x in v) / (m * (k - 1))
    if msb + (k - 1) * msw == 0:
        return None
    return (msb - msw) / (msb + (k - 1) * msw)


def fisher(a: int, b: int, c: int, d: int) -> float:
    n, r1, c1 = a + b + c + d, a + b, a + c
    pr = lambda x: comb(r1, x) * comb(n - r1, c1 - x) / comb(n, c1)
    p0 = pr(a)
    return sum(pr(x) for x in range(max(0, c1 - (n - r1)), min(r1, c1) + 1) if pr(x) <= p0 * (1 + 1e-9))


# --- ranks and correlations -------------------------------------------------------------------------------------
def rank(v: list[float]) -> list[float]:
    idx, r, i = sorted(range(len(v)), key=lambda k: v[k]), [0.0] * len(v), 0
    while i < len(idx):
        j = i
        while j + 1 < len(idx) and v[idx[j + 1]] == v[idx[i]]:
            j += 1
        for k in range(i, j + 1):
            r[idx[k]] = (i + j) / 2
        i = j + 1
    return r


def pearson(x: list[float], y: list[float]) -> float | None:
    mx, my = sum(x) / len(x), sum(y) / len(y)
    sx = math.sqrt(sum((a - mx) ** 2 for a in x))
    sy = math.sqrt(sum((b - my) ** 2 for b in y))
    if sx == 0 or sy == 0:
        return None
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sx * sy)


def spearman(x: list[float], y: list[float]) -> float | None:
    return pearson(rank(x), rank(y))


def kendall(x: list[float], y: list[float]) -> float | None:
    """Kendall tau-b."""
    n = len(x)
    conc = disc = tx = ty = 0
    for i in range(n):
        for j in range(i + 1, n):
            dx, dy = x[i] - x[j], y[i] - y[j]
            if dx == 0 and dy == 0:
                continue
            if dx == 0:
                tx += 1
            elif dy == 0:
                ty += 1
            elif dx * dy > 0:
                conc += 1
            else:
                disc += 1
    den = math.sqrt((conc + disc + tx) * (conc + disc + ty))
    return None if den == 0 else (conc - disc) / den


def discordant_pairs(x: list[float], y: list[float]) -> int:
    """Pairs ordered strictly one way by x and strictly the other way by y."""
    return sum((x[i] - x[j]) * (y[i] - y[j]) < 0 for i in range(len(x)) for j in range(i + 1, len(x)))


# --- Bradley-Terry (as results/paper/make_versus_tables.py) ------------------------------------------------------
def bt(gs: list[dict], names: list[str], iters: int = 400) -> dict[str, float]:
    w, n = collections.Counter(), collections.Counter()
    for g in gs:
        s = 1.0 if g["result"] == "p1" else 0.0 if g["result"] == "p2" else 0.5
        w[g["p1"]] += s
        w[g["p2"]] += 1 - s
        n[frozenset((g["p1"], g["p2"]))] += 1
    p = {m: 1.0 for m in names}
    for _ in range(iters):
        new = {}
        for m in names:
            den = sum(n[frozenset((m, o))] / (p[m] + p[o]) for o in names if o != m and n[frozenset((m, o))])
            new[m] = (w[m] + 0.1) / den if den else p[m]
        mean = math.exp(sum(math.log(v) for v in new.values()) / len(new))
        p = {m: v / mean for m, v in new.items()}
    return {m: math.log(v) for m, v in p.items()}


# --- a two-parameter item-response model -------------------------------------------------------------------------
def irt_2pl(wins: list[list[int]], trials: int, iters: int = 6000, lr: float = 0.05,
            sd_theta: float = 1.0, sd_b: float = 2.0, sd_loga: float = 0.5) -> tuple[list[float], list[float], list[float]]:
    """MAP fit of P(win) = sigmoid(a_m (theta_j - b_m)) to wins[j][m] of `trials` games, with normal priors on
    theta, b and log a (needed: only a few players). Plain gradient ascent; returns (theta, a, b)."""
    J, M = len(wins), len(wins[0])
    th = [0.0] * J
    la = [0.0] * M
    b = [0.0] * M
    sig = lambda z: 1 / (1 + math.exp(-max(-35.0, min(35.0, z))))
    for it in range(iters):
        gth = [-t / sd_theta ** 2 for t in th]
        gla = [-x / sd_loga ** 2 for x in la]
        gb = [-x / sd_b ** 2 for x in b]
        for j in range(J):
            for m in range(M):
                a = math.exp(la[m])
                p = sig(a * (th[j] - b[m]))
                r = wins[j][m] - trials * p  # d loglik / d z
                gth[j] += r * a
                gb[m] -= r * a
                gla[m] += r * a * (th[j] - b[m])
        step = lr / (1 + it / 2000)
        th = [t + step * g for t, g in zip(th, gth)]
        la = [x + step * g for x, g in zip(la, gla)]
        b = [x + step * g for x, g in zip(b, gb)]
    return th, [math.exp(x) for x in la], b
