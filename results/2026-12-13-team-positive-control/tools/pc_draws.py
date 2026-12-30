"""A10 (plan section 4): the fixed coin draws for the realized teams, made before any counted game. Free, no model.

Every counted game is played by all four pairings of the strict letter specialists (sp-AB, sp-BA, sp-AA, sp-BB), so the
draws only choose which pairing each realized team plays on each game; they cannot change any game. For each of the 105
games of variations 29-31 (R1 and R2 use only these), in the order variations 29, 30, 31 and, within each, maps 1 to 35,
one random.Random(20261213), made once for the whole table, gives two fair coins:
  s   tank 1's role (A or B);
  t2  the independent team's tank 2 role.
The coordinated team plays (s, the other role), the doubled team (s, s), and the independent team (s, t2). Each tank's
role is A or B with chance one half in all three teams; only how tank 2's role depends on tank 1's differs.
The fixed table gives tank 1 role A in 66 of the 105 games. This is harmless: on each game the three teams share tank 1's
role, so every contrast compares pairings with the same tank 1 (AB against AA, or BA against BB); the imbalance only
weights the A-led comparison more than the B-led one, in every team alike.

    python3 -I pc_draws.py            prints the table, its counts and its SHA-256 (the plan quotes the hash)
"""
import hashlib
import random
import sys

SEED = 20261213
MAPS = tuple(range(1, 36))
VARIATIONS = (29, 30, 31)
OTHER = {"A": "B", "B": "A"}


def draws(maps=MAPS, variations=VARIATIONS, seed=SEED):
    rnd = random.Random(seed)
    out = {}
    for v in variations:
        for m in maps:
            s = rnd.choice("AB")
            t2 = rnd.choice("AB")
            out[(m, v)] = (s, t2)
    return out


def teams(d):
    """{(map, variation): {"COORD": pairing, "DOUBLED": pairing, "INDEP": pairing}} with pairings like "AB"."""
    return {k: {"COORD": s + OTHER[s], "DOUBLED": s + s, "INDEP": s + t2} for k, (s, t2) in d.items()}


def table_text(d):
    return "".join(f"{m}\t{v}\t{s}\t{t2}\n" for (m, v), (s, t2) in sorted(d.items(), key=lambda kv: (kv[0][1], kv[0][0])))


def digest(d):
    return hashlib.sha256(table_text(d).encode()).hexdigest()


if __name__ == "__main__":
    d = draws()
    sys.stdout.write("map\tvariation\ttank1\tindep_tank2\n" + table_text(d))
    t = teams(d)
    n_same = sum(x["INDEP"] == x["DOUBLED"] for x in t.values())
    print(f"# {len(d)} games; tank 1 plays A in {sum(s == 'A' for s, _ in d.values())}; the independent team doubles up in "
          f"{n_same} and matches in {len(d) - n_same}; sha256 {digest(d)}")
