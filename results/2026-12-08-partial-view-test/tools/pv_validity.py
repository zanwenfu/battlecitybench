"""Validity checks of the registered test games, batch by batch (plan section 6: stop at the first surprise, and a
surprise is a validity failure only). Runs the registered function pv_report.validity() unchanged, with --verify (every
log replayed by replay.verify_log, which also recomputes "seen", "killed" and "on_field"), on the variations given. It
computes no outcome: no wins, no contrasts. Also checks the batch log (every batch exited 0, nothing on stderr) and the
rows (every game ended won, eagle, dead or timeout). Paced for the shared laptop (paced.py).

usage: python3 -I -B pv_validity.py --variations 14 --json OUT.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import paced  # noqa: E402

paced.install()
C = paced.C
import pv_report as REP  # noqa: E402  (the registered report; its validity() is used unchanged)

TEST = Path("${BCB_REPO}/results/2026-12-08-partial-view-test")
DONORS = Path("${BCB_REPO}/results/2026-12-08-partial-view-practice/runs")
CODE = "${BCB_REPO}/python"
R = 8


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--variations", required=True)
    ap.add_argument("--json", required=True)
    ap.add_argument("--no-verify", action="store_true", help="skip the replay of every log (pv_report.py --verify does it)")
    args = ap.parse_args()
    variations = C.PV.numbers(args.variations)
    games, problems = {}, []
    for arm, (team, cells) in REP.arms(R).items():
        games[arm], found = C.load_arm(TEST / "runs", team, cells, variations, C.MAPS)
        problems += found
    out = {"variations": variations, "games_per_arm": {a: len(g) for a, g in games.items()},
           "games": sum(len(g) for g in games.values())}
    out["validity"] = REP.validity(games, problems, DONORS, CODE, not args.no_verify, 1)
    out["verified_by_replay"] = not args.no_verify
    batches = [json.loads(line) for line in (TEST / "outputs/batch_log.jsonl").read_text().splitlines() if line.strip()]
    mine = [b for b in batches if b["variation"] in variations]
    out["batches"] = {"count": len(mine), "games": sum(b["games"] for b in mine),
                      "nonzero_exit": [b["batch"] for b in mine if b["exit"] != 0],
                      "stderr": [b["batch"] for b in mine if b["stderr_tail"]]}
    rows = [json.loads(line) for f in sorted((TEST / "rows").glob("*.jsonl")) for line in f.read_text().splitlines()
            if line.strip()]
    rows = [r for r in rows if r["variation"] in variations]
    out["rows"] = {"count": len(rows), "results": {k: sum(r["result"] == k for r in rows) for k in
                                                    sorted({r["result"] for r in rows})},
                   "bad_results": [(r["team"], r["view"], r["map"], r["variation"], r["result"]) for r in rows
                                   if r["result"] not in C.PV.GAME_RESULTS]}
    out["scrambled_donors_by_rule"] = all(
        g.config.get("donor") == C.PV.log_name("share", g.view, g.map, g.variation - 13)
        and g.config.get("scramble") == {"offset": 10, "shift": 1} for arm in ("PX", "FX") for g in games[arm].values())
    out["pacing"] = paced.LOG
    out["ok"] = bool(out["validity"]["ok"] and not out["batches"]["nonzero_exit"] and not out["batches"]["stderr"]
                     and not out["rows"]["bad_results"] and out["rows"]["count"] == out["games"]
                     and all(n == 35 * len(variations) for n in out["games_per_arm"].values())
                     and out["scrambled_donors_by_rule"])
    Path(args.json).write_text(json.dumps(out, indent=1, default=str) + "\n")
    v = out["validity"]
    print(json.dumps({"ok": out["ok"], "games": out["games"], "games_per_arm": out["games_per_arm"],
                      "load": len(v["load"]), "test22": len(v["test22"]), "test28": len(v["test28"]),
                      "test23": len(v["test23"]), "verify": len(v["verify"]), "batches": out["batches"],
                      "rows": out["rows"], "scrambled_donors_by_rule": out["scrambled_donors_by_rule"]}, indent=1))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
