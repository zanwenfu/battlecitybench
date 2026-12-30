"""A10: plant faults in the tools one at a time and check that test_pc.py catches each one. Free, no model, no game.

    python3 -I planted_faults.py [FROM TO]

Each fault is one text replacement in a copy of tools/ (the repo's own files are never changed). A replacement that
changes nothing is the check's own control: the tests must pass on it. A fault whose text is no longer in its file is
printed as NOT APPLIED and counted as missed. Prints one line a fault and the count caught.
FROM TO runs faults FROM to TO - 1 only (each run of the tests takes about 5 s; slices keep a call under 2 minutes)."""
import shutil, subprocess, sys, tempfile
from pathlib import Path
REPO = Path(__file__).resolve().parents[3]
SRC = Path(__file__).resolve().parent
M = [
 ("pc_report.py", 'w["sp-AB"][k] + w["sp-BA"][k] - w["sp-AA"][k] - w["sp-BB"][k], 2', 'w["sp-AB"][k] + w["sp-AA"][k] - w["sp-BA"][k] - w["sp-BB"][k], 2'),
 ("pc_report.py", 'c2_vals = {k: w["ff"][k] - w["heed"][k]', 'c2_vals = {k: w["heed"][k] - w["ff"][k]'),
 ("pc_report.py", 'h1, h2 = S.holm([c1["p"], c2["p"]])', 'h1, h2 = c1["p"], c2["p"]'),
 ("pc_report.py", 'if key in games[team]:', 'if False:'),
 ("pc_report.py", 'if have != want_keys:', 'if not have <= want_keys:'),
 ("pc_report.py", 'if r["replay_problems"]:', 'if False:'),
 ("pc_report.py", 'if c != commit:', 'if False:'),
 ("pc_report.py", 'return int(r["result"] == "won")', 'return int(r["result"] in ("won", "timeout"))'),
 ("pc_report.py", 'if res["interval_points"][1] < MARGIN_POINTS:', 'if res["interval_points"][1] <= MARGIN_POINTS:'),
 ("pc_report.py", 'MARGIN_POINTS = S.points(13)', 'MARGIN_POINTS = S.points(12)'),
 ("pc_report.py", 'SIZES = {105: (29, 30, 31), 210: (29, 30, 31, 32, 33, 34)}', 'SIZES = {105: (29, 30, 31), 210: (29, 30, 31, 32, 33)}'),
 ("pc_report.py", 'if set(D.draws()) <= set(keys):', 'if set(keys) <= set(D.draws()):'),
 ("pc_report.py", 'if p_holm < 0.05 and res["games"] > 0:\n        return "(a) found: the matched strict', 'if p_holm <= 0.05 and res["games"] > 0:\n        return "(a) found: the matched strict'),
 ("pc_report.py", 'if (cfg.get("p2") or {}).get("model") != MODELS[team][1]:', 'if False:'),
 ("pc_report.py", '"decision_ticks": 30,', '"decision_ticks": cfg.get("decision_ticks"),'),
 ("pc_report.py", 'if key[1] not in variations or key[0] not in maps:', 'if key[0] not in maps:'),
 ("pc_report.py", 'if r["result"] not in ENDED:', 'if False:'),
 ("pc_report.py", 'times["doubled, hunted set" if parity(letter) == p[0] else "doubled, unhunted set"]', 'times["doubled, unhunted set" if parity(letter) == p[0] else "doubled, hunted set"]'),
 ("pc_stats.py", 'nd[k - x] += c', 'nd[k] += c'),
 ("pc_stats.py", 'return Fraction(s[lo], scale), Fraction(s[b - lo - 1], scale)', 'return Fraction(s[lo], scale), Fraction(s[b - lo], scale)'),
 ("pc_stats.py", 'running = max(running, min(1.0, (len(ps) - rank) * ps[i]))', 'running = min(1.0, (len(ps) - rank) * ps[i])'),
 ("pc_stats.py", 'if v.denominator != 1:', 'if False:'),
 ("pc_teams.py", 'return "A" if (ord(letter[-1]) - ord("A")) % 2 == 0 else "B"', 'return "A" if (ord(letter[-1]) - ord("A")) % 2 == 1 else "B"'),
 ("pc_teams.py", 'if (m := LETTER.match(line)) and parity_of(m.group(1)) != self.parity:', 'if (m := LETTER.match(line)) and parity_of(m.group(1)) == self.parity:'),
 ("pc_teams.py", "def numbers(text):", "def numbers(text):"),  # no-op control (must NOT be caught)
 ("pc_teams.py", '                if spot and spot[0] < i < spot[1] and (e := SPOT_ENEMY.match(line)) and e.group(1) in other:\n                    continue\n                out.append(line)\n            return "\\n".join(out)\n\n    return ParityScript', '                out.append(line)\n            return "\\n".join(out)\n\n    return ParityScript'),
 ("pc_teams.py", 'a.model, b.model = f"script-parity-{m.group(1)}", f"script-parity-{m.group(2)}"', 'a.model, b.model = f"script-parity-{m.group(1)}", f"script-parity-{m.group(1)}"'),
 ("pc_teams.py", 'a, b = P(m.group(1)), P(m.group(2))', 'a, b = P(m.group(1)), P(m.group(1))'),
 ("pc_teams.py", 'if (d.plan or "").startswith(("Dodge.", "Right now.")):\n                return d\n            b = TP', 'if False:\n                return d\n            b = TP'),
 ("pc_draws.py", 'return {k: {"COORD": s + OTHER[s], "DOUBLED": s + s, "INDEP": s + t2}', 'return {k: {"COORD": s + OTHER[s], "DOUBLED": s + OTHER[s], "INDEP": s + t2}'),
 ("pc_draws.py", 'SEED = 20261213', 'SEED = 20261214'),
 ("pc_report.py", 'held_mine += "Held: not mine" in', 'held_mine += "Held: teammate" in'),
 ("pc_teams.py", 'if e and e.group(1) in other:', 'if e and e.group(1) not in other:'),
 ("pc_teams.py", 'for w in sorted(ways_out(user, d)):', 'for w in sorted(ways_out(user, d))[:1]:'),
 ("pc_report.py", 'pw = lambda k, team: w[f"sp-{realized[k][team]}"][k]', 'pw = lambda k, team: w[f"sp-{realized[k]["COORD"]}"][k]'),
 # added after the independent check (Sun 13 Dec): the soft-split test H, the dose reading, the realized wins, the
 # enemies of each set destroyed, and the plan's size as the default
 ("pc_report.py", 'w["half-LR"][k] + w["half-RL"][k] - w["half-LL"][k] - w["half-RR"][k], 2', 'w["half-LR"][k] + w["half-LL"][k] - w["half-RL"][k] - w["half-RR"][k], 2'),
 ("pc_report.py", 'h = contrast(h_vals, maps, 2, n)', 'h = contrast(c1_vals, maps, 2, n)'),
 ("pc_report.py", 'if res["interval_points"][1] < MARGIN_POINTS:\n        sign = ""', 'if res["interval_points"][1] <= MARGIN_POINTS:\n        sign = ""'),
 ("pc_report.py", '        if res["p"] < 0.05:\n            sign = "; and above 0', '        if res["p"] <= 0.05:\n            sign = "; and above 0'),
 ("pc_report.py", 'if res["p"] < 0.05 and res["games"] > 0:\n        return "(b) found, and a gain', 'if res["p"] < 0.05:\n        return "(b) found, and a gain'),
 ("pc_report.py", 'if not c1["reading"].startswith("(a)"):', 'if c1["reading"].startswith("(b)"):'),
 ("pc_report.py", '    if h["reading"].startswith("(a)"):\n        return ("shown', '    if not h["reading"].startswith("(c)"):\n        return ("shown'),
 ("pc_report.py", 'out["realized_wins"] = {t: sum(pw(k, t) for k in rk)', 'out["realized_wins"] = {t: sum(pw(k, "COORD") for k in rk)'),
 ("pc_report.py", 'gone = seen if result == "won" else seen - (fields[-1][1] if fields else set())', 'gone = seen - (fields[-1][1] if fields else set())'),
 ("pc_report.py", 'gone = seen if result == "won" else seen - (fields[-1][1] if fields else set())', 'gone = seen if result == "won" else seen - (fields[0][1] if fields else set())'),
 ("pc_report.py", 'by_set["doubled, hunted set"] += k[p[0]]', 'by_set["doubled, hunted set"] += k["B" if p[0] == "A" else "A"]'),
 ("pc_report.py", 'out["enemies_destroyed_a_game_by_set"] = {k: v / (2 * n)', 'out["enemies_destroyed_a_game_by_set"] = {k: v / n'),
 ("pc_report.py", 'COUNTED_VARIATIONS = SIZES[210]', 'COUNTED_VARIATIONS = SIZES[105]'),
 ("pc_report.py", 'choices=sorted(SIZES), default=210)', 'choices=sorted(SIZES), default=105)'),
 ("pc_report.py", 'MODELS.update({f"half-{p}": ("script-split", "script-split") for p in HALF_PAIRINGS})', 'MODELS.update({f"half-{p}": ("script-split", "script-split") for p in HALF_PAIRINGS[:3]})'),
 ("pc_teams.py", 'HALVES = {"L": 0, "R": 1}', 'HALVES = {"L": 1, "R": 0}'),
 ("pc_teams.py", 'return TP.Script("split", HALVES[m.group(1)]), TP.Script("split", HALVES[m.group(2)])', 'return TP.Script("split", HALVES[m.group(1)]), TP.Script("split", HALVES[m.group(1)])'),
 # added Sun 13 Dec, about 11 am ET: the printed difference the plan's description of the enemies destroyed reads
 ("pc_report.py", "s['doubled, unhunted set'] - s['doubled, hunted set']", "s['doubled, hunted set'] - s['doubled, unhunted set']"),
 # added after the second independent check (Sun 13 Dec, about 5 pm ET): C1 minus H, the two splits compared
 ("pc_report.py", 'd = contrast({k: c1_vals[k] - h_vals[k] for k in keys}, maps, 2, n)', 'd = contrast({k: h_vals[k] - c1_vals[k] for k in keys}, maps, 2, n)'),
 ("pc_report.py", 'd = contrast({k: c1_vals[k] - h_vals[k] for k in keys}, maps, 2, n)', 'd = contrast({k: c1_vals[k] for k in keys}, maps, 2, n)'),
 ("pc_report.py", 'd = contrast({k: c1_vals[k] - h_vals[k] for k in keys}, maps, 2, n)', 'd = contrast({k: c1_vals[k] - h_vals[k] for k in keys}, maps[:-1], 2, n)'),
 ("pc_report.py", '    if res["p"] < 0.05 and res["games"] > 0:\n        return ("(a) found: the strict', '    if res["p"] <= 0.05 and res["games"] > 0:\n        return ("(a) found: the strict'),
 ("pc_report.py", '    if res["p"] < 0.05 and res["games"] > 0:\n        return ("(a) found: the strict', '    if res["p"] < 0.05:\n        return ("(a) found: the strict'),
 ("pc_report.py", '    if res["p"] < 0.05 and res["games"] < 0:\n        return "(b) reversed: the soft', '    if res["p"] < 0.05 and res["games"] > 0:\n        return "(b) reversed: the soft'),
 ("pc_report.py", 'd["reading"] = read_d(d)', 'd["reading"] = read_h(d)'),
]
caught = 0; real = 0
lo, hi = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, len(M))
for i, (f, old, new) in list(enumerate(M))[lo:hi]:
    with tempfile.TemporaryDirectory() as tmp:
        dst = Path(tmp) / "results/2026-12-13-team-positive-control/tools"
        dst.parent.mkdir(parents=True)
        shutil.copytree(SRC, dst, ignore=shutil.ignore_patterns("__pycache__", "planted_faults.py"))
        # the tests import repo paths (python/, A3b tools, November team tools) through HERE.parents[2]: link them in
        for rel in ("python", "results/2026-12-08-team-gap-repeat", "results/2026-11-14-team-fixes", "results/2026-11-04-baselines"):
            (Path(tmp) / rel).parent.mkdir(parents=True, exist_ok=True)
            (Path(tmp) / rel).symlink_to(REPO / rel)
        p = dst / f; s = p.read_text()
        if old not in s:  # a fault whose text is gone is a broken check, never a silent skip
            real += 1
            print(i, "NOT APPLIED (counted as missed)", f, old[:60]); continue
        p.write_text(s.replace(old, new, 1))
        r = subprocess.run([str(REPO / ".venv/bin/python"), "-I", "-m", "unittest", "discover", "-s", str(dst), "-p", "test_pc.py"],
                           capture_output=True, text=True)
        noop = old == new
        ok = (r.returncode != 0)
        if noop:
            print(i, "control (no change):", "wrongly failed" if ok else "passes, as it should")
        else:
            real += 1; caught += ok
            print(i, "CAUGHT" if ok else "MISSED", f, "|", new[:70].replace("\n", " "))
print(f"{caught} of {real} planted faults caught (faults {lo} to {min(hi, len(M)) - 1} of 0 to {len(M) - 1})")
