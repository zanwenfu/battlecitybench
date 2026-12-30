"""EXPLORATORY ONLY, not part of the pre-registered design: reader variants for a possible redesign of the partial-view
scripted control (A3a), played on the practice games (maps 1-35 x variations 1-3, R = 8) to give a cheap estimate of
each option's gain. Free: scripted players only, no model, no API call. Written 8 Dec 2026, about 1:12 am ET, after the
power statement of the registered design came out near zero (results/2026-12-08-partial-view-practice/README.md).

These games are NOT inputs to any registered rule. Picking the best of several variants on the same practice games
overstates its gain, so any variant taken forward needs its own pre-registered plan, committed before any of its test
games, on seeds no game has used.

Every variant is a subclass of the registered TeamScript (results/2026-12-07-partial-view/tools/pv_teams.py); the
registered code is not changed. Variants (the channel is the share sender's unless named "none"):
  trusting      the registered secondary reader (team "share-trusting", arm PT): acts on every sighting, also on enemies
                it sees, with a 4-cell goal window.
  guard         the main reader, but it acts only on sightings in the lower half of the map (reported row >= 12), so it
                goes only toward enemies near the base; never toward enemies far up the map.
  avoid         the main reader, plus one step before the firing-spot step: if a sighting it cannot see itself faces its
                tank along a row or column it shares (the 2 x 2 boxes overlap in that row or column, and the enemy faces
                toward it), it drives 2 cells sideways (the side with more free room in DRIVING, no line of fire within
                2 cells). Plan "Avoid C." It acts only when the follower's answer is "Turret.", "Power-up." or
                "Firing spot.".
  noexplore     the main reader with the exploring step switched off; played twice, with the share channel and with
                the share-nothing channel (the reference team then stands as a turret whenever it sees no enemy, the
                straw man the design rejected; this only measures how much the exploring step absorbs).
The reference for trusting, guard and avoid is the registered share-nothing arm at R = 8: with an empty channel none of
these readers ever acts, so its games are the same games.

usage (repo root): python3 -I -B results/2026-12-08-partial-view-practice/tools/pv_variants.py --variant V --channel
                   share|none --runs DIR --out ROWS --variations 1 --maps 1-35
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("pv_teams", REPO / "results/2026-12-07-partial-view/tools/pv_teams.py")
PV = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(PV)

VARIANTS = ("trusting", "guard", "avoid", "noexplore")
GUARD_ROW = 12.0
AVOID_CELLS = 2.0
VIEW = 8


class Variant(PV.TeamScript):
    def __init__(self, variant: str, channel: str, slot: int) -> None:
        team = "share-trusting" if variant == "trusting" else channel
        super().__init__(team, slot)
        self.variant = variant
        self.counts["avoid"] = 0

    def sighting(self, text):
        if self.variant != "guard":
            return super().sighting(text)
        from battle_city_bench.llm.claude import Decision
        mine = {e[0] for e in text.enemies}
        options = []
        for letter, row, col, _ in PV.parse_message(text.message_from_teammate(text.turn - 1)):
            if letter in mine or row < GUARD_ROW:
                continue
            steps = text.path(row, col, text.cells)
            if steps:
                options.append((len(steps), letter, steps))
        for _, letter, steps in sorted(options, key=lambda o: (o[0], o[1])):
            if (cells := text.leg(steps)) is not None:
                return Decision(steps[0], False, f"Sighting {letter}.", cells=cells)
        return None

    def explore(self, text):
        return None if self.variant == "noexplore" else super().explore(text)

    def avoid(self, text):
        from battle_city_bench.llm.claude import Decision
        mine = {e[0] for e in text.enemies}
        for letter, r, c, face in PV.parse_message(text.message_from_teammate(text.turn - 1)):
            if letter in mine:
                continue
            same_row = abs(r - text.row) < PV.TANK and ((face == "right" and c < text.col) or (face == "left" and c > text.col))
            same_col = abs(c - text.col) < PV.TANK and ((face == "down" and r < text.row) or (face == "up" and r > text.row))
            if not (same_row or same_col):
                continue
            sides = ("up", "down") if same_row else ("left", "right")
            ok = [(text.drives[d][0], d) for d in sides
                  if text.drives[d][0] >= AVOID_CELLS and (text.drives[d][1] is None or text.drives[d][1] >= AVOID_CELLS)]
            if ok:
                _, d = max(ok, key=lambda o: (o[0], -sides.index(o[1])))
                return Decision(d, False, f"Avoid {letter}.", cells=AVOID_CELLS)
        return None

    def added_steps(self, text, user):
        if self.variant == "avoid" and text.on_field:
            base = self.careful(user.replace("YOU (P2):", "YOU (P1):")).plan
            if base in ("Turret.", "Power-up.", "Firing spot.") and (d := self.avoid(text)) is not None:
                self.counts["avoid"] += 1
                return d
        return super().added_steps(text, user)


def log_name(variant: str, channel: str, stage: int, seed: int) -> str:
    return f"pvx-{variant}-{channel}_r{VIEW}_stage{stage}_seed{seed}.jsonl"


def play(variant: str, channel: str, runs: Path, stage: int, seed: int) -> dict:
    sys.path.insert(0, str(REPO / "python"))
    from battle_city_bench.llm.run import run_episode
    log = runs / log_name(variant, channel, stage, seed)
    players = tuple(Variant(variant, channel, slot) for slot in (0, 1))
    summary = run_episode(players[0], p2=players[1], stage=str(stage), seed=seed, decision_ticks=30, max_seconds=180,
                          assist=True, log_path=log, log_prompts=False, progress_every=0, talk=True, view_window=VIEW,
                          config={"team": players[0].team, "exploratory_variant": variant, "channel": channel})
    return {"map": stage, "variation": seed, "variant": variant, "channel": channel, "result": summary["result"],
            "won": summary["result"] == "won",
            "team_kills": sum(summary["kills"].values()) + sum(summary["p2"]["kills"].values()),
            "turns": summary["turns"], "wall_seconds": summary["wall_seconds"], "log": log.name,
            **{k: sum(p.counts[k] for p in players) for k in ("sighting", "exploring", "avoid")}}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", required=True, choices=VARIANTS)
    ap.add_argument("--channel", required=True, choices=("share", "none"))
    ap.add_argument("--runs", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--variations", required=True)
    ap.add_argument("--maps", default="1-35")
    a = ap.parse_args()
    seeds, maps = PV.numbers(a.variations), PV.numbers(a.maps)
    if any(v not in PV.PRACTICE_VARIATIONS for v in seeds):
        ap.error("exploratory variants play the practice variations 1-3 only")
    runs = Path(a.runs)
    runs.mkdir(parents=True, exist_ok=True)
    rows = [play(a.variant, a.channel, runs, m, v) for v in seeds for m in maps]
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text("".join(json.dumps(r) + "\n" for r in rows))
    bad = [(r["map"], r["variation"], r["result"]) for r in rows if r["result"] not in PV.GAME_RESULTS]
    print(f"{a.variant}/{a.channel}: {len(rows)} games; sighting {sum(r['sighting'] for r in rows)}, exploring "
          f"{sum(r['exploring'] for r in rows)}, avoid {sum(r['avoid'] for r in rows)}"
          + (f"; FAILED (validity): {bad}" if bad else ""), flush=True)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
