"""The screen's report and the decision rule fixed before it ran (plan: research_notes/coordination_control_plan_2026-11-18.md,
step 1). Reads the games files of one run_cc.sh batch.

    python3 -I calibration_report.py GAMES_DIR LABEL "RULES" [OUT]       (RULES as given to run_cc.sh)

For each rule and team: games, wins, base lost, both tanks out, time up, enemies destroyed a game (credited kills), armor
tanks destroyed a game and of them by a pair of hits, and the replay check (search games: also as predicted).
A game counts as replaying exactly only if it was also played under the rule its file is named for.
Decision rule: a rule qualifies when the joint search wins at least 2 more of the games than the stronger separate search
(the same computation) and destroys more enemies a game. The qualifying rule with the largest gap in wins is chosen (ties:
the larger gap in enemies destroyed). Step 2 is proposed only if a rule qualifies and every game replays exactly (search
games also as predicted). The script teams are reported, not used in the rule.
"""
import json
import sys
from pathlib import Path

TEAMS = [("separate", "search"), ("joint", "search"), ("strong", "search"), ("heed", "script"), ("focus", "script"),
         ("guard", "script"), ("guard2", "script")]


def tag(rule):
    if rule == "none":
        return "none"
    key, _, value = rule.partition("=")
    return f"pair{value}" if key == "pair" else "open-" + value.replace(",", "-")


def rule_of(rule):
    """The (armor_pair, eagle_open) a game played under RULE records."""
    if rule == "none":
        return None, None
    key, _, value = rule.partition("=")
    return (int(value), None) if key == "pair" else (None, value.split(","))


def load(folder, label, team, kind, rule):
    name = f"games-{label}-{team}-{tag(rule)}.jsonl" if kind == "search" else f"games-{label}-script-{team}-{tag(rule)}.jsonl"
    path = Path(folder) / name
    rows = [json.loads(line) for line in open(path) if line.strip()] if path.exists() else []
    # Added before the screen ran, after the test batch showed one rule's games file taking another's (a check, not a
    # change to the rule): a game filed under a rule it was not played under fails the replay check below.
    for r in rows:
        r["wrong_rule"] = (r.get("armor_pair"), r.get("eagle_open")) != rule_of(rule)
    return rows


def stats(rows, kind):
    n = len(rows)
    if n == 0:
        return None
    kills = [sum(r["kills"]) if kind == "search" else r["kills_p1"] + r["kills_p2"] for r in rows]
    ok = sum(r.get("problems", 1) == 0 and not r["wrong_rule"] and (kind == "script" or bool(r.get("as_predicted"))) for r in rows)
    return {"n": n, "won": sum(r.get("result") == "won" for r in rows), "eagle": sum(r.get("result") == "eagle" for r in rows),
            "dead": sum(r.get("result") == "dead" for r in rows), "timeout": sum(r.get("result") == "timeout" for r in rows),
            "destroyed": sum(kills) / n, "armor": sum(sum(r["armor_kills"]) for r in rows) / n,
            "paired": sum(sum(r.get("armor_pair_kills") or [0, 0]) for r in rows) / n, "ok": ok}


def main(folder, label, rules, out=None):
    L = []
    S = {}
    for rule in rules:
        L.append(f"Rule {rule}:")
        L.append(f"  {'team':9} {'games':>5} {'won':>4} {'base lost':>9} {'both out':>8} {'time up':>7} {'destroyed':>9} "
                 f"{'armor':>6} {'paired':>6} {'replay ok':>9}")
        for team, kind in TEAMS:
            s = S[(team, rule)] = stats(load(folder, label, team, kind, rule), kind)
            if s is None:
                L.append(f"  {team:9} (no games)")
                continue
            L.append(f"  {team:9} {s['n']:5d} {s['won']:4d} {s['eagle']:9d} {s['dead']:8d} {s['timeout']:7d} {s['destroyed']:9.2f} "
                     f"{s['armor']:6.2f} {s['paired']:6.2f} {s['ok']:6d}/{s['n']}")
    every_ok = all(s["ok"] == s["n"] for s in S.values() if s is not None)
    L += ["", "Decision rule (fixed before the run): joint wins at least 2 more games than the stronger separate search,",
          "and destroys more enemies a game; the largest gap in wins is chosen."]
    best = None
    for rule in rules:
        j, s = S[("joint", rule)], S[("strong", rule)]
        if j is None or s is None:
            L.append(f"  {rule}: games missing")
            continue
        dw, dd = j["won"] - s["won"], j["destroyed"] - s["destroyed"]
        qualifies = dw >= 2 and dd > 0
        L.append(f"  {rule}: joint {j['won']} won of {j['n']}, stronger separate {s['won']} of {s['n']} ({dw:+d}); enemies destroyed "
                 f"{dd:+.2f} a game; {'qualifies' if qualifies else 'does not qualify'}")
        if qualifies and (best is None or (dw, dd) > best[1:]):
            best = (rule, dw, dd)
    L.append(f"  every game replays exactly (search games also as predicted): {every_ok}")
    L.append(f"  chosen: {best[0] if best else 'none'}; step 2: {'propose the counted run' if best and every_ok else 'STOP (report; no counted run)'}")
    text = "\n".join(L) + "\n"
    print(text)
    if out:
        Path(out).write_text(text)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3].split(), *(sys.argv[4:5]))
