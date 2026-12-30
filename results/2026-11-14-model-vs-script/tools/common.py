"""Shared pieces: the study's interval convention (the 35 maps resampled, their games together, 10,000 draws, seed 1)."""
import random

DRAWS = 10_000


def boot(maps, fn, levels=(0.95,)):
    """fn(list of maps) -> number. Returns {level: (lo, hi)} percentile intervals over maps resampled with replacement."""
    rnd = random.Random(1)
    xs = sorted(fn([maps[rnd.randrange(len(maps))] for _ in maps]) for _ in range(DRAWS))
    out = {}
    for lv in levels:
        a = (1 - lv) / 2
        out[lv] = (xs[int(a * DRAWS)], xs[int((1 - a) * DRAWS) - 1])
    return out


def fmt(x, ci, f="+.2f"):
    return f"{x:{f}} ({ci[0]:{f}} to {ci[1]:{f}})"


def load_numbers():
    """results/2026-11-12-numbers/tools/numbers.py, loaded under another name (its own name is the stdlib's)."""
    import importlib.util
    from pathlib import Path
    path = Path(__file__).resolve().parents[2] / "2026-11-12-numbers/tools/numbers.py"
    spec = importlib.util.spec_from_file_location("study_numbers", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
