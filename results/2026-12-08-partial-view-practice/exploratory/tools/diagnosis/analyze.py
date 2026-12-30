"""Tables from extract.py's per-game events (read-only). usage: python3 -I -B analyze.py OUT_DIR JSON_OUT"""
from __future__ import annotations

import collections
import glob
import json
import sys

ARMS = ["share_r26", "none_r8", "none_r6", "none_r4", "share_r8"]
WINDOWS = (1, 2, 4)


def load(out: str, arm: str) -> dict:
    rows = [json.load(open(f)) for f in sorted(glob.glob(f"{out}/{arm}/*.json"))]
    return {(r["map"], r["variation"]): r for r in rows}


def death_class(e: dict, w: int) -> str:
    """own: the dead tank's own window held the killer at one of its last w decision turns (lags 0..w-1);
    mate: not own, but the teammate's window held it at lags 1..w, so a sighting written then would have reached the
    dead tank at one of those same decision turns; neither: otherwise."""
    s, lags = e["slot"], e["lags"]
    if any(lags[k] and lags[k]["seen"][s] for k in range(w)):
        return "own"
    if any(lags[k] and lags[k]["seen"][1 - s] for k in range(1, w + 1)):
        return "mate"
    return "neither"


def eagle_class(e: dict, w: int) -> str:
    """For an eagle lost to an enemy: 'tank' if either tank's window held the shooter at one of the last w decision
    turns (lags 0..w-1); 'neither' otherwise. 'told' (a subset of 'tank'): some tank held it at lags 1..w, so a
    sighting could have reached the other tank in time."""
    lags = e["lags"]
    if any(lags[k] and (lags[k]["seen"][0] or lags[k]["seen"][1]) for k in range(w)):
        return "tank"
    return "neither"


def eagle_told(e: dict, w: int) -> bool:
    lags = e["lags"]
    return any(lags[k] and (lags[k]["seen"][0] or lags[k]["seen"][1]) for k in range(1, w + 1))


def arm_tables(games: dict) -> dict:
    t: dict = {"games": len(games)}
    ends = collections.Counter()
    for g in games.values():
        if g["result"] == "eagle":
            e = next(x for x in g["events"] if x["kind"] == "eagle")
            ends["eagle_by_own_bullet" if e["side"] == "player" else "eagle_by_enemy"] += 1
        else:
            ends[g["result"]] += 1
    t["ends"] = dict(ends)
    deaths = [dict(e, game=k) for k, g in games.items() for e in g["events"] if e["kind"] == "death"]
    t["deaths"] = len(deaths)
    t["deaths_per_game"] = len(deaths) / len(games)
    t["death_classes"] = {w: dict(collections.Counter(death_class(e, w) for e in deaths)) for w in WINDOWS}
    # caveats
    t["death_killer_gone_at_last_turn"] = sum(not e["lags"][0]["on_field"] for e in deaths)
    t["death_bullet_flying_at_last_turn"] = sum(e["bullet_in_flight"] for e in deaths)
    t["death_bullet_in_own_view_at_last_turn"] = sum(e["bullet_in_own_view"] for e in deaths)
    t["death_neither4_but_bullet_in_own_view"] = sum(death_class(e, 4) == "neither" and e["bullet_in_own_view"] for e in deaths)
    t["death_own_seen_only_earlier"] = {  # not in own window at lags 0..w-1, but at some lag w..5
        w: sum(death_class(e, w) != "own" and any(e["lags"][k] and e["lags"][k]["seen"][e["slot"]]
                                                   for k in range(w, 6)) for e in deaths) for w in WINDOWS}
    t["death_mate_saw_only_too_late"] = {  # the teammate held it at lag 0 only (its message would come after the death)
        w: sum(death_class(e, w) == "neither" and e["lags"][0]["seen"][1 - e["slot"]] for e in deaths) for w in WINDOWS}
    t["death_mate_class_mate_on_field"] = sum(death_class(e, 4) == "mate" and e["mate_on_field"] for e in deaths)
    t["death_killer_never_seen_6"] = sum(not any(L and (L["seen"][0] or L["seen"][1]) for L in e["lags"]) for e in deaths)
    # where the killer was at the last decision turn (Chebyshev distance in cells to the dead tank, top-left corners)
    bins = collections.Counter()
    for e in deaths:
        d = e["lags"][0]["dist"][e["slot"]]
        bins["gone" if d is None else ("<6" if d < 6 else "6-8" if d < 8 else "8-10" if d < 10 else "10-14" if d < 14 else ">=14")] += 1
    t["killer_distance_last_turn"] = dict(bins)
    # the share team: was the killer named in a message the dead tank read at its last w decision turns
    t["death_named_in_message_read"] = {w: sum(any(e["letter"] in m for m in e["msgs_read"][:w]) for e in deaths)
                                        for w in WINDOWS}
    t["death_mate_class_named"] = sum(death_class(e, 4) == "mate" and any(e["letter"] in m for m in e["msgs_read"][:4])
                                      for e in deaths)
    eagles = [dict(e, game=k) for k, g in games.items() for e in g["events"] if e["kind"] == "eagle"]
    enemy_eagles = [e for e in eagles if e["side"] == "bot"]
    t["eagle_lost"] = len(eagles)
    t["eagle_by_enemy"] = len(enemy_eagles)
    t["eagle_classes"] = {w: dict(collections.Counter(eagle_class(e, w) for e in enemy_eagles)) for w in WINDOWS}
    t["eagle_told"] = {w: sum(eagle_told(e, w) for e in enemy_eagles) for w in WINDOWS}
    t["eagle_shooter_gone_at_last_turn"] = sum(not e["lags"][0]["on_field"] for e in enemy_eagles)
    t["eagle_bullet_flying_at_last_turn"] = sum(e["bullet_in_flight"] for e in enemy_eagles)
    t["eagle_seen_only_earlier"] = {w: sum(eagle_class(e, w) == "neither" and any(
        e["lags"][k] and (e["lags"][k]["seen"][0] or e["lags"][k]["seen"][1]) for k in range(w, 6)) for e in enemy_eagles)
        for w in WINDOWS}
    return t


def loss_cause(g: dict, w: int) -> dict:
    """How a lost game was lost, and whether a sighting message could have carried the decisive threat in time."""
    if g["result"] == "eagle":
        e = next(x for x in g["events"] if x["kind"] == "eagle")
        if e["side"] == "player":
            return {"how": "eagle_own_bullet", "told": False}
        c = eagle_class(e, w)
        return {"how": f"eagle_{c}", "told": eagle_told(e, w)}
    if g["result"] == "dead":
        ds = [e for e in g["events"] if e["kind"] == "death"]
        classes = [death_class(e, w) for e in ds]
        return {"how": f"dead_last_{classes[-1]}", "told": classes[-1] == "mate", "any_mate": "mate" in classes,
                "n_mate": classes.count("mate"), "n_neither": classes.count("neither"), "n_own": classes.count("own"),
                "deaths": len(ds)}
    return {"how": g["result"], "told": False}


def main() -> int:
    out, json_out = sys.argv[1], sys.argv[2]
    arms = {a: load(out, a) for a in ARMS}
    report = {"arms": {a: arm_tables(g) for a, g in arms.items()}}
    full = arms["share_r26"]
    extra = {}
    for a in ("none_r8", "none_r6", "none_r4", "share_r8"):
        g = arms[a]
        keys = sorted(set(full) & set(g))
        lost_here = [k for k in keys if full[k]["result"] == "won" and g[k]["result"] != "won"]
        won_here = [k for k in keys if full[k]["result"] != "won" and g[k]["result"] == "won"]
        all_lost = [k for k in keys if g[k]["result"] != "won"]
        row = {"full_won_arm_lost": len(lost_here), "full_lost_arm_won": len(won_here),
               "net": len(lost_here) - len(won_here), "arm_losses": len(all_lost)}
        for w in WINDOWS:
            causes = [loss_cause(g[k], w) for k in lost_here]
            row[f"w{w}"] = {
                "how": dict(collections.Counter(c["how"] for c in causes)),
                "told_decisive": sum(c["told"] for c in causes),
                "told_any": sum(c["told"] or c.get("any_mate", False) for c in causes),
                "all_losses_told_decisive": sum(loss_cause(g[k], w)["told"] for k in all_lost),
                "all_losses_told_any": sum(loss_cause(g[k], w)["told"] or loss_cause(g[k], w).get("any_mate", False)
                                           for k in all_lost),
                "all_losses_how": dict(collections.Counter(loss_cause(g[k], w)["how"] for k in all_lost)),
            }
        row["lost_here_games"] = [f"m{k[0]}v{k[1]}" for k in lost_here]
        extra[a] = row
    report["extra_losses_vs_full_view"] = extra
    # Deaths per game, paired over the same (map, variation), arm minus full view
    report["extra_deaths_per_game"] = {a: (sum(sum(e["kind"] == "death" for e in arms[a][k]["events"]) for k in full)
                                           - sum(sum(e["kind"] == "death" for e in full[k]["events"]) for k in full)) / len(full)
                                       for a in ARMS}
    with open(json_out, "w") as f:
        json.dump(report, f, indent=1, default=str)
    for a, t in report["arms"].items():
        print(f"== {a}: ends {t['ends']}; deaths {t['deaths']} ({t['deaths_per_game']:.2f}/game)")
        for w in WINDOWS:
            print(f"   W={w}: deaths {t['death_classes'][w]}; eagle(enemy {t['eagle_by_enemy']}) {t['eagle_classes'][w]}, told {t['eagle_told'][w]}")
        print(f"   killer gone at last turn {t['death_killer_gone_at_last_turn']}; bullet flying at last turn {t['death_bullet_flying_at_last_turn']}, in own view {t['death_bullet_in_own_view_at_last_turn']}; neither(W4) but bullet in own view {t['death_neither4_but_bullet_in_own_view']}")
        print(f"   own seen only earlier {t['death_own_seen_only_earlier']}; mate saw only too late {t['death_mate_saw_only_too_late']}; killer never seen in 6 turns {t['death_killer_never_seen_6']}")
        print(f"   killer distance last turn {t['killer_distance_last_turn']}")
        print(f"   named in message read {t['death_named_in_message_read']}; mate-class & named {t['death_mate_class_named']}; mate-class & mate on field {t['death_mate_class_mate_on_field']}")
        print(f"   eagle shooter gone {t['eagle_shooter_gone_at_last_turn']}, bullet flying {t['eagle_bullet_flying_at_last_turn']}, seen only earlier {t['eagle_seen_only_earlier']}")
    for a, row in extra.items():
        print(f"== extra vs full view, {a}: full won & arm lost {row['full_won_arm_lost']}, reverse {row['full_lost_arm_won']}, net {row['net']}, arm losses {row['arm_losses']}")
        for w in WINDOWS:
            print(f"   W={w}: {row[f'w{w}']}")
    print("extra deaths per game vs full", {a: round(v, 2) for a, v in report["extra_deaths_per_game"].items()})
    return 0


if __name__ == "__main__":
    sys.exit(main())
