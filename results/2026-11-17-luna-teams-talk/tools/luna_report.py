"""Luna for teams and talk: the measures fixed in research_notes/luna_teams_talk_plan_2026-11-17.md (free; saved game
records only; no game is played and no model is called).

    python3 -I results/2026-11-17-luna-teams-talk/tools/luna_report.py SCRATCH_DIR [OUT]      # repo root

Luna's games: outputs/luna_t_runs.tar.xz (the Luna pair, prompt v1.2 team rules, maps 1-35 x variations 6-8) and
outputs/luna_k_runs.tar.xz (Luna with the channel, prompt 1.2-talk, maps 1-35 x variation 6). The heeding script team
and Luna alone as for the Haiku pair (results/2026-11-15-haiku-team-power): the scripts' variation 6 from
results/2026-11-14-team-fixes, variations 7-8 from outputs/heed78_runs.tar.xz there; Luna alone from
results/paper/per_game.csv (table common105). The Haiku pair, for description: results/2026-11-15-haiku-team-power.

  T against the scripts (105 pairs): PL1 wins (exact sign-flip by map); the win ratio; PL2 team kills; gain over alone in
      kills and in wins; base lost; both tanks out; lives lost; hits on the teammate; same target above chance; staying put.
  K against T on variation 6 (35 pairs): PL3 standing still (pooled over the answers on the field, label swap by map);
      PL4 wins (exact sign-flip by map); team kills; the nearer tank's distance from the eagle; same target above chance;
      hits on the teammate; standing still at the first turn.
95% intervals from 10,000 resamples of the maps with their variations (seed 1).
"""
import csv
import importlib.util
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "results"
OUT_DIR = Path(__file__).resolve().parents[1] / "outputs"


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


RR = module("replication_report", R / "2026-11-17-talk-replication/tools/replication_report.py")
RV, HP = RR.RV, RR.HP


def main(scratch, out_file=None):
    scratch = Path(scratch)
    assert not scratch.exists() or not any(scratch.iterdir()), "SCRATCH_DIR must be empty"
    mean = statistics.mean
    T = RR.load([OUT_DIR / "luna_t_runs.tar.xz"], lambda n: True, scratch / "t")
    K = RR.load([OUT_DIR / "luna_k_runs.tar.xz"], lambda n: True, scratch / "k")
    assert not any(g["talk"] for g in T.values()) and all(g["talk"] for g in K.values())
    heed = {**HP.load([R / "2026-11-14-team-fixes/outputs/team_runs_new.tar.xz"], lambda n: n.startswith("team_runs_heed/"),
                      scratch / "h6"),
            **HP.load([R / "2026-11-15-haiku-team-power/outputs/heed78_runs.tar.xz"], lambda n: True, scratch / "h78")}
    haiku = {**HP.load(RV.TALK, lambda n: "-notalk_" in n and "_seed6." in n, scratch / "k6"),
             **HP.load([R / "2026-11-15-haiku-team-power/outputs/haiku78_runs.tar.xz"], lambda n: "_seed7." in n or "_seed8." in n,
                       scratch / "k78")}
    alone = {}
    for r in csv.DictReader(open(R / "paper/per_game.csv")):
        if r["table"] == "common105":
            alone.setdefault(r["player"], {})[(int(r["map"]), int(r["variation"]))] = {"kills": float(r["kills"]),
                                                                                       "won": r["result"] == "won"}
    L, S = alone["gpt-6-luna"], alone["Hint follower, careful (baseline)"]
    keys = sorted(set(T) & set(heed))
    partial = len(keys) < 105
    maps = sorted({m for m, _ in keys})
    bm = {m: [k for k in keys if k[0] == m] for m in maps}
    lines = [f"Luna for teams and talk. Luna pair games: {len(T)}; Luna talk games: {len(K)}"
           + (" (PARTIAL)" if partial or len(K) < 35 else "") + ".",
           f"Unusable answers: pair {sum(T[k]['unusable'] for k in T)} of {sum(T[k]['answers'] for k in T)}, talk "
           f"{sum(K[k]['unusable'] for k in K)} of {sum(K[k]['answers'] for k in K)}. Kills from the turn outcomes match every "
           f"summary: {'yes' if all(g['match'] for g in list(T.values()) + list(K.values())) else 'NO'}.", ""]

    def row(label, f, p=None, how=""):
        lo, hi = RR.boot(maps, f)
        ptxt = f"; p = {p:.4f} ({how})" if p is not None else ""
        lines.append(f"  {label:46}{f(maps):+8.2f}  ({lo:+.2f} to {hi:+.2f}){ptxt}{'  CLEAR' if lo > 0 or hi < 0 else ''}")

    lines.append(f"T, the Luna pair, against the heeding scripts ({len(keys)} pairs, maps {maps[0]}-{maps[-1]}):")
    for name, g in (("Luna pair", T), ("heeding scripts", heed), ("Haiku pair", haiku)):
        ks = [k for k in keys if k in g]
        lines.append(f"    {name:16} won {sum(g[k]['won'] for k in ks):3} of {len(ks)}; kills {mean([g[k]['kills'] for k in ks]):5.2f}; "
                   f"base lost {sum(g[k]['eagle'] for k in ks)}; both out {sum(g[k]['dead'] for k in ks)}; hits on mate "
                   f"{mean([g[k]['ff'] for k in ks]):.2f}; staying put {100 * sum(g[k]['still'] for k in ks) / sum(g[k]['field'] for k in ks):.1f}%")
    d = {m: sum(T[k]["won"] - heed[k]["won"] for k in bm[m]) for m in maps}
    row("PL1 wins (points)", lambda ms: 100 * sum(d[m] for m in ms) / sum(len(bm[m]) for m in ms),
        RV.sign_flip_exact(list(d.values())), "sign-flip, exact")
    row("win ratio (net share of pairs)", lambda ms: mean([HP.win_ratio_point(T[k], heed[k]) for m in ms for k in bm[m]]))
    row("PL2 team kills", lambda ms: mean([T[k]["kills"] - heed[k]["kills"] for m in ms for k in bm[m]]))
    row("gain over alone, kills", lambda ms: mean([(T[k]["kills"] - L[k]["kills"]) - (heed[k]["kills"] - S[k]["kills"])
                                                   for m in ms for k in bm[m]]))
    row("gain over alone, wins (points)", lambda ms: 100 * mean([(T[k]["won"] - L[k]["won"]) - (heed[k]["won"] - S[k]["won"])
                                                                 for m in ms for k in bm[m]]))
    for label, field, scale in (("base lost (points)", "eagle", 100), ("both tanks out (points)", "dead", 100),
                                ("lives lost", "lives", 1), ("hits on the teammate a game", "ff", 1)):
        row(label, lambda ms, field=field, scale=scale: scale * mean([T[k][field] - heed[k][field] for m in ms for k in bm[m]]))

    def above(g, ms):
        ks = [k for m in ms for k in bm[m]]
        return 100 * (sum(g[k]["same"] for k in ks) - sum(g[k]["chance"] for k in ks)) / max(1, sum(g[k]["both"] for k in ks))
    row("same target above chance (points)", lambda ms: above(T, ms) - above(heed, ms))
    row("staying put (points)", lambda ms: 100 * (sum(T[k]["still"] for m in ms for k in bm[m]) / sum(T[k]["field"] for m in ms for k in bm[m])
                                                  - sum(heed[k]["still"] for m in ms for k in bm[m]) / sum(heed[k]["field"] for m in ms for k in bm[m])))
    lines.append(f"  Alone on the same games: Luna {mean([L[k]['kills'] for k in keys]):.2f} kills, {sum(L[k]['won'] for k in keys)} wins; "
               f"careful script {mean([S[k]['kills'] for k in keys]):.2f} kills, {sum(S[k]['won'] for k in keys)} wins.")

    # K against T on variation 6
    k6 = sorted(k for k in K if k in T)
    km = sorted({m for m, _ in k6})
    lines += ["", f"K, Luna with the channel, against the Luna pair on variation 6 ({len(k6)} pairs):"]
    per = {m: ((K[(m, 6)]["still"], K[(m, 6)]["field"]), (T[(m, 6)]["still"], T[(m, 6)]["field"])) for m in km}
    est, p = RV.swap_pooled(per)
    lo, hi = RR.boot(km, lambda ms: 100 * (sum(per[m][0][0] for m in ms) / sum(per[m][0][1] for m in ms)
                                           - sum(per[m][1][0] for m in ms) / sum(per[m][1][1] for m in ms)))
    lines.append(f"  PL3 standing still (points)                    {100 * est:+8.2f}  ({lo:+.2f} to {hi:+.2f}); p = {p:.4f} (label swap by map)"
               f"{'  CLEAR' if lo > 0 or hi < 0 else ''}   [talk {100 * sum(per[m][0][0] for m in km) / sum(per[m][0][1] for m in km):.1f}%, "
               f"no talk {100 * sum(per[m][1][0] for m in km) / sum(per[m][1][1] for m in km):.1f}%]")
    d = {m: K[(m, 6)]["won"] - T[(m, 6)]["won"] for m in km}
    lo, hi = RR.boot(km, lambda ms: 100 * mean([d[m] for m in ms]))
    lines.append(f"  PL4 wins (points)                              {100 * mean(d.values()):+8.2f}  ({lo:+.2f} to {hi:+.2f}); "
               f"p = {RV.sign_flip_exact(list(d.values())):.4f} (sign-flip, exact)   [talk {sum(K[(m, 6)]['won'] for m in km)}, "
               f"no talk {sum(T[(m, 6)]['won'] for m in km)} of {len(km)}]")
    per = {m: ((sum(K[(m, 6)]["near"]), len(K[(m, 6)]["near"])), (sum(T[(m, 6)]["near"]), len(T[(m, 6)]["near"]))) for m in km}
    est, p = RV.swap_pooled(per)
    lines.append(f"  nearer tank from the eagle (cells)             {est:+8.2f}; p = {p:.4f} (label swap by map)")
    for label, field in (("team kills", "kills"), ("hits on the teammate a game", "ff")):
        f = lambda ms, field=field: mean([K[(m, 6)][field] - T[(m, 6)][field] for m in ms])  # noqa: E731
        lo, hi = RR.boot(km, f)
        lines.append(f"  {label:46}{f(km):+8.2f}  ({lo:+.2f} to {hi:+.2f})")
    d = {m: K[(m, 6)]["first"] - T[(m, 6)]["first"] for m in km}
    lines.append(f"  standing still at the first turn               {100 * sum(d.values()) / (2 * len(km)):+8.2f} points; "
               f"p = {RV.sign_flip_exact(list(d.values())):.4f}   [talk {sum(K[(m, 6)]['first'] for m in km)}, no talk "
               f"{sum(T[(m, 6)]['first'] for m in km)} of {2 * len(km)}]")
    text = "\n".join(lines) + "\n"
    if out_file:
        Path(out_file).write_text(text)
    print(text)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
