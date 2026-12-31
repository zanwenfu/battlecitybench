"""Second computation of the result, sharing no code with probe6.py: map totals only, exact p by adding up all sign patterns."""
import json
from collections import Counter
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[1]
stop = {}
for f in sorted((R / "outputs").glob("answers_*.jsonl")):
    for line in f.read_text().splitlines():
        a = json.loads(line)
        stop[a["id"], a["version"]] = a["move"] == "stop"
ids = sorted({i for i, _ in stop})
maps = sorted({i.split("-")[0] for i in ids})
tot = np.array([[sum(stop[i, v] for i in ids if i.startswith(m + "-")) for v in ("A0", "C0", "D0")] for m in maps])
n = np.array([sum(i.startswith(m + "-") for i in ids) for m in maps])
print(len(ids), "moments,", len(maps), "maps, moments a map", sorted(set(n.tolist())), "; stops", dict(zip(("A0", "C0", "D0"), tot.sum(0).tolist())))
pick = np.random.default_rng(20261230).integers(0, len(maps), (200000, len(maps)))
s, k = tot[pick].sum(1), n[pick].sum(1)


def show(name, w):
    w = np.array(w)
    lo, hi = np.percentile(100 * (s @ w) / k, [2.5, 97.5])
    d, dist = tot @ w, Counter({0: 1})
    for x in d.tolist():
        new = Counter()
        for t, c in dist.items():
            new[t + x] += c
            new[t - x] += c
        dist = new
    p = sum(c for t, c in dist.items() if abs(t) >= abs(d.sum())) / 2 ** len(maps)
    print(f"{name}: {100 * d.sum() / n.sum():+.2f} ({lo:+.2f} to {hi:+.2f}), exact p {p:.2g}")


show("A0 - D0", [1, 0, -1])
show("C0 - D0", [0, 1, -1])
show("A0 - C0", [1, -1, 0])
show("2 C0 - A0 - D0", [-1, 2, -1])
share = 100 * (s[:, 1] - s[:, 2]) / (s[:, 0] - s[:, 2])
print(f"share {100 * (tot[:, 1].sum() - tot[:, 2].sum()) / (tot[:, 0].sum() - tot[:, 2].sum()):.1f}% ({np.percentile(share, 2.5):.1f} to {np.percentile(share, 97.5):.1f}); share of draws above 50%: {100 * np.mean(share > 50):.2f}%")
