"""EXPLORATORY redesign, not part of the pre-registered design: the "full-use reader" for the partial-view scripted
control (A3a). Asked for by the coordinating session on 8 Dec 2026, about 1:12 am ET, after the registered practice
games gave a sharing gain near zero at every window size while losing sight cost the share-nothing team 15.2 to 44.8
points of 105 games (16 to 47 wins) against the full-view team. Free: scripted players only, no model, no API call. No engine or prompt change: the reader
reads the same turn text, and only TEAM TALK carries what the teammate saw.

The registered reader uses a teammate's sightings only to drive toward them when nothing else applies. The full-use
reader also merges the teammate's reported enemies (from its message of the turn before, one turn old; letters already
in its own ENEMIES IN YOUR VIEW list are skipped, since its own view is exact and newer) into two more uses:
  aim     a reported enemy straight ahead of one of its four facings: its 2 x 2 box contains the line of the tank's
          bullet (the reported row, or col, within 1.0 cell of the tank's), and the gap from the tank's front to the
          enemy's box is shorter than the distance LINES OF FIRE gives for the first thing hit that way (brick, steel or
          the map edge). Directions whose LINES OF FIRE line names the teammate or the eagle are never used. If the gun
          is ready (YOU line "gun ready"), it turns that way and fires (plan "Reported shot C."), nearest first.
  avoid   if the gun is not ready and such a reported enemy faces the tank along that clear line, it drives 2 cells
          sideways, to the side with more free room in DRIVING and no line of fire within 2 cells (plan "Avoid C.").
Both act only while the tank is on the field and only when the careful follower's own answer for steps 1-4 is
"Firing spot.", "Power-up." or "Turret." (so a dodge from a seen bullet, a RIGHT NOW order and a seen clear shot come
first). Then the registered sighting step (drive toward a reported enemy until it is in view), the power-up step, the
exploring step and the turret answer follow unchanged.

What follows by construction, checked on the games:
  - With an empty channel (share nothing) the reader never acts on a message, so its games are the registered
    share-nothing games (checked action for action against them).
  - In the full view every reported enemy is in the tank's own list, so nothing changes there either.
The senders (share, share nothing, scrambled with the registered rule and donors) are the registered ones; the donors
of a scrambled game are the full-use share games of the same view.

Logs use the registered names (pv-<team>_r<R>_stage<m>_seed<v>.jsonl) in their own folder, so the registered tools
(pv_window.py scramble and power, pv_gate.py thresholds) read them unchanged; each config also says "reader":
"full-use".

usage (repo root): python3 -I -B results/2026-12-08-partial-view-practice/tools/pv_fulluse.py --runs DIR --out ROWS
                   --team share|none|scrambled --view R --variations V --maps 1-35 [--donors DIR]
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("pv_teams", REPO / "results/2026-12-07-partial-view/tools/pv_teams.py")
PV = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(PV)

LOF_LINE = re.compile(r"^\s+(up|down|left|right)\s+-> (.*)$")
FIRST_AT = re.compile(r"^(?:brick|steel|the map edge) at ([0-9.]+) cells")
GUN_READY = re.compile(r"^YOU \(P[12]\): .* - gun ready,", re.M)
ALIGN = 1.0  # cells: the reported box must contain the bullet's line (the tank's row or col within this)
AVOID_CELLS = 2.0
ACTS_ON = ("Firing spot.", "Power-up.", "Turret.")
OPPOSITE = {"up": "down", "down": "up", "left": "right", "right": "left"}


def lines_of_fire(user: str) -> dict[str, str]:
    """LINES OF FIRE: direction -> what the bullet hits first, as the text gives it."""
    out = {}
    for line in PV.section(user.split("\n"), "LINES OF FIRE (") or []:
        if m := LOF_LINE.match(line):
            out[m[1]] = m[2]
    if set(out) != set(PV.DIRS):
        raise ValueError("LINES OF FIRE does not give all four directions")
    return out


def lane_to(text, r: float, c: float) -> tuple[str, float] | None:
    """The direction in which a reported 2 x 2 box at (r, c) lies straight ahead of the tank, and the gap from the
    tank's front to the box (cells); None if it is not in line."""
    if abs(r - text.row) < ALIGN:
        if c >= text.col + PV.TANK - 0.5:
            return "right", max(c - (text.col + PV.TANK), 0.0)
        if c + PV.TANK <= text.col + 0.5:
            return "left", max(text.col - (c + PV.TANK), 0.0)
    if abs(c - text.col) < ALIGN:
        if r >= text.row + PV.TANK - 0.5:
            return "down", max(r - (text.row + PV.TANK), 0.0)
        if r + PV.TANK <= text.row + 0.5:
            return "up", max(text.row - (r + PV.TANK), 0.0)
    return None


class FullUse(PV.TeamScript):
    def __init__(self, team: str, slot: int, donor=None, scramble=PV.SCRAMBLES[0]) -> None:
        super().__init__(team, slot, donor, scramble)
        self.model = f"script-pv-{team}-fulluse"
        self.counts.update({"reported_shot": 0, "avoid": 0})

    def reported(self, text):
        mine = {e[0] for e in text.enemies}
        return [s for s in PV.parse_message(text.message_from_teammate(text.turn - 1)) if s[0] not in mine]

    def aim_or_avoid(self, text, user: str):
        from battle_city_bench.llm.claude import Decision
        lof = lines_of_fire(user)
        ready = GUN_READY.search(user) is not None
        shots, threats = [], []
        for letter, r, c, face in self.reported(text):
            lane = lane_to(text, r, c)
            if lane is None:
                continue
            d, gap = lane
            first = lof[d]
            if "YOUR TEAMMATE" in first or "YOUR EAGLE" in first:
                continue
            m = FIRST_AT.match(first)
            if m is None or gap >= float(m[1]):
                continue  # something solid comes first, or the line names a seen enemy (the follower handles it)
            shots.append((gap, letter, d))
            if face == OPPOSITE[d]:
                threats.append((gap, letter, d))
        if ready and shots:
            gap, letter, d = min(shots)
            return Decision("stop" if d == text.facing else f"face_{d}", True, f"Reported shot {letter}."), "reported_shot"
        if not ready and threats:
            _, letter, d = min(threats)
            sides = ("up", "down") if d in ("left", "right") else ("left", "right")
            ok = [(text.drives[s][0], -i, s) for i, s in enumerate(sides)
                  if text.drives[s][0] >= AVOID_CELLS and (text.drives[s][1] is None or text.drives[s][1] >= AVOID_CELLS)]
            if ok:
                return Decision(max(ok)[2], False, f"Avoid {letter}.", cells=AVOID_CELLS), "avoid"
        return None, None

    def added_steps(self, text, user):
        if text.on_field:
            base = self.careful(user.replace("YOU (P2):", "YOU (P1):")).plan
            if base in ACTS_ON:
                d, kind = self.aim_or_avoid(text, user)
                if d is not None:
                    self.counts[kind] += 1
                    return d
        return super().added_steps(text, user)


def play(job: dict) -> dict:
    sys.path.insert(0, str(REPO / "python"))
    from battle_city_bench.llm.run import run_episode
    team, view, stage, seed = job["team"], job["view"], job["stage"], job["seed"]
    log = Path(job["runs"]) / PV.log_name(team, view, stage, seed)
    config = {"team": team, "reader": "full-use"}
    donor = job.get("donor")
    if team == "scrambled":
        config.update(donor=Path(donor).name, donor_sha256=PV.sha256_of(donor), scramble={"offset": 10, "shift": 1})
    players = tuple(FullUse(team, slot, donor) for slot in (0, 1))
    summary = run_episode(players[0], p2=players[1], stage=str(stage), seed=seed, decision_ticks=30, max_seconds=180,
                          assist=True, log_path=log, log_prompts=False, progress_every=0, talk=True, view_window=view,
                          config=config)
    return {"map": stage, "variation": seed, "team": team, "view": view, "reader": "full-use",
            "result": summary["result"], "won": summary["result"] == "won",
            "kills_p1": sum(summary["kills"].values()), "kills_p2": sum(summary["p2"]["kills"].values()),
            "turns": summary["turns"], "wall_seconds": summary["wall_seconds"], "log": log.name,
            **{k: sum(p.counts[k] for p in players) for k in ("sighting", "exploring", "reported_shot", "avoid")}}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--team", required=True, choices=("share", "none", "scrambled"))
    ap.add_argument("--view", required=True, type=int, choices=(4, 6, 8))
    ap.add_argument("--variations", required=True)
    ap.add_argument("--maps", default="1-35")
    ap.add_argument("--donors")
    a = ap.parse_args()
    seeds, maps = PV.numbers(a.variations), PV.numbers(a.maps)
    if any(v not in PV.PRACTICE_VARIATIONS for v in seeds):
        ap.error("the full-use reader plays the practice variations 1-3 only")
    runs = Path(a.runs)
    runs.mkdir(parents=True, exist_ok=True)
    jobs = []
    for v in seeds:
        for m in maps:
            job = {"team": a.team, "view": a.view, "stage": m, "seed": v, "runs": str(runs)}
            if a.team == "scrambled":
                donor = Path(a.donors) / PV.log_name("share", a.view, m, PV.donor_variation(v))
                if not donor.is_file():
                    ap.error(f"no donor game {donor}")
                job["donor"] = str(donor)
            jobs.append(job)
    rows = [play(j) for j in jobs]
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text("".join(json.dumps(r) + "\n" for r in rows))
    bad = [(r["map"], r["variation"], r["result"]) for r in rows if r["result"] not in PV.GAME_RESULTS]
    print(f"full-use {a.team}, view {a.view}: {len(rows)} games; {sum(r['won'] for r in rows)} won; reported shots "
          f"{sum(r['reported_shot'] for r in rows)}, avoid {sum(r['avoid'] for r in rows)}, sighting "
          f"{sum(r['sighting'] for r in rows)}, exploring {sum(r['exploring'] for r in rows)}"
          + (f"; FAILED (validity): {bad}" if bad else ""), flush=True)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
