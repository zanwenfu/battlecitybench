"""The script teams in the coordination control's counted run (plan: research_notes/coordination_control_plan_2026-11-18.md,
step 2; reported only, not part of any planned comparison): each team under the rule against the same team in the base
game, on the same 105 games (maps 1-35, variations 6-8), and the four teams against each other under the rule.

    python3 -I results/2026-11-18-coordination-control/tools/cc_scripts_report.py GAMES_DIR TAG [OUT]

GAMES_DIR holds games-full-script-<team>-<TAG>.jsonl (the rule's games) and games-base-script-<team>-none.jsonl (the base
games played with this run). The other base games are the saved ones: heed on variation 6 (results/2026-11-14-team-fixes)
and 7-8 (results/2026-11-15-haiku-team-power), focus and guard on variation 6 (results/2026-11-15-team-control).
"""
import json
import sys
from pathlib import Path

R = Path(__file__).resolve().parents[2]
TEAMS = ["heed", "focus", "guard", "guard2"]


def rows(path):
    return {(r["stage"], r["seed"]): r for r in (json.loads(x) for x in open(path) if x.strip())} if Path(path).exists() else {}


def main(folder, tag, out=None):
    folder = Path(folder)
    saved = {"heed": [R / "2026-11-14-team-fixes/outputs/team_pairs_heed.jsonl", R / "2026-11-15-haiku-team-power/outputs/heed78.jsonl"],
             "focus": [R / "2026-11-15-team-control/outputs/team_pairs_focus.jsonl"],
             "guard": [R / "2026-11-15-team-control/outputs/team_pairs_guard.jsonl"], "guard2": []}
    rule, base = {}, {}
    for t in TEAMS:
        rule[t] = rows(folder / f"games-full-script-{t}-{tag}.jsonl")
        base[t] = {}
        for p in saved[t] + [folder / f"games-base-script-{t}-none.jsonl"]:
            for k, r in rows(p).items():
                assert k not in base[t], (t, "two base games for", k)
                base[t][k] = r
    keys = sorted(set.intersection(*(set(rule[t]) & set(base[t]) for t in TEAMS)))
    problems = sum(r.get("problems", 0) for t in TEAMS for r in rule[t].values())
    L = [f"Script teams, rule {tag} against the base game: {len(keys)} games common to every team and both games "
         f"(maps {keys[0][0]}-{keys[-1][0]}, variations {sorted({v for _, v in keys})}); replay problems in the rule's games: {problems}.", "",
         f"  {'team':8}{'won, rule':>10}{'won, base':>10}{'change':>8}{'base lost, rule':>16}{'base lost, base':>16}{'kills, rule':>12}{'kills, base':>12}"]
    for t in TEAMS:
        a, b = [rule[t][k] for k in keys], [base[t][k] for k in keys]
        wa, wb = sum(r["result"] == "won" for r in a), sum(r["result"] == "won" for r in b)
        ea, eb = sum(r["result"] == "eagle" for r in a), sum(r["result"] == "eagle" for r in b)
        ka = sum(r["kills_p1"] + r["kills_p2"] for r in a) / len(a)
        kb = sum(r["kills_p1"] + r["kills_p2"] for r in b) / len(b)
        L.append(f"  {t:8}{wa:>10}{wb:>10}{wa - wb:>+8}{ea:>16}{eb:>16}{ka:>12.2f}{kb:>12.2f}")
    paired = {t: sum(sum(r.get("armor_pair_kills") or [0, 0]) for r in rule[t].values()) / max(1, len(rule[t])) for t in TEAMS}
    L += ["", "  armor tanks destroyed by a pair of hits a game, under the rule: " + ", ".join(f"{t} {v:.2f}" for t, v in paired.items())]
    text = "\n".join(L)
    print(text)
    if out:
        Path(out).write_text(text + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
