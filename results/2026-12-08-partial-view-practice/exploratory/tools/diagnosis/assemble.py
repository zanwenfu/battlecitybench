import json, glob, collections, sys, hashlib
D = "<temporary folder>"
val = {}
for arm in ["share_r26", "none_r8", "none_r6", "none_r4", "share_r8"]:
    rows = [json.load(open(f)) for f in sorted(glob.glob(f"{D}/out/{arm}/*.json"))]
    checks = agree = 0
    dm = em = amb = 0
    for r in rows:
        ev = r["events"]
        got = [sum(e["kind"] == "death" and e["slot"] == s for e in ev) for s in (0, 1)]
        dm += got != r["deaths_logged"]
        ee = [e for e in ev if e["kind"] == "eagle"]
        em += (r["result"] == "eagle") != (len(ee) == 1)
        amb += sum(e.get("near_candidates") != 1 for e in ee)
        for e in ev:
            for L in e.get("lags") or []:
                if L:
                    for s in (0, 1):
                        checks += 1; agree += L["box"][s] == L["seen"][s]
    val[arm] = {"games": len(rows), "replay_left_log": sum(bool(r["problems"]) for r in rows),
                "games_whose_death_count_differs_from_summary": dm, "eagle_games_without_one_eagle_hit": em,
                "eagle_hits_with_other_than_one_candidate_bullet": amb,
                "window_rule_vs_logged_seen_checks": checks, "agree": agree}
out = {
    "what": "Exploratory diagnosis (not a registered measure): why a smaller view loses games, and whether a teammate could have reported the cause in time. Practice games only (maps 1-35 x practice variations 1-3); no game played; no test variation read.",
    "made": "Tue 8 Dec 2026, about 1:52 am ET",
    "definitions": {
        "T": "the decision turn whose 30-frame step holds the event (the last state the players read before it)",
        "last W turns": "the states read at T, T-1, ..., T-W+1 (W = 1, 2, 4; 4 turns = 2 s of game time)",
        "own": "the killer was in the dead tank's own window (its logged 'seen') at one of its last W turns",
        "teammate in time": "not own, but the killer was in the teammate's window at T-1 ... T-W, so a sighting written then would have reached the dead tank at one of its last W turns (messages arrive one turn later)",
        "neither": "neither of the above",
        "eagle seen": "the enemy that broke the eagle was in either tank's window at one of the last W turns",
        "eagle told": "it was in some tank's window at T-1 ... T-W, so a sighting could have reached the other tank in time",
        "strict bound": "a lost game counts if it holds a 'teammate in time' death (W = 4) or an eagle loss that is 'told'",
        "generous bound": "strict, plus deaths where the teammate had the killer in view at least one turn before the dead tank first did (within W = 4)",
        "killer": "the tank that fired the bullet that destroyed the player tank, from the engine's own hit record (the bullet's tankId)",
    },
    "validity": val,
    "server": {"diag_bundle_sha256": hashlib.sha256(open(f"{D}/diag_server.mjs", "rb").read()).hexdigest(),
               "stock_rebuild_sha256": hashlib.sha256(open(f"{D}/stock_server.mjs", "rb").read()).hexdigest(),
               "note": "the stock rebuild from env/src equals env/dist/server.mjs, the bundle that played the games (e5e82c08...)"},
    "tables": json.load(open(f"{D}/report.json")),
    "lead_time": json.load(open(f"{D}/lead.json")),
    "bounds_w4": json.load(open(f"{D}/bound.json")),
}
json.dump(out, open(sys.argv[1], "w"), indent=1, default=str)
for a, v in val.items(): print(a, v)
