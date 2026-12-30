"""A fairer scripted positive control for team wins: the teams (free; no model; plan: ../plan.md).

Every player is November's heeding script (results/2026-11-14-team-fixes/tools/team_pairs.py, Script("heed")): it
takes every clear shot, follows DANGER and RIGHT NOW, drives to the quickest firing spot, and holds fire when LINES OF
FIRE names its teammate first. Played by the same run_episode call as A10's games (two tanks, turn mode, 30 frames an
answer, 180 s, hints on). The enemy sets are A10's: set A is the enemies lettered A, C, E, ...; set B is B, D, F, ...

Teams (P1 first, P2 second):
  heed      November's heeding team, unchanged: both tanks go for any enemy.
  pr-XY     priority by firing spot. The heeding script, except where it drives: when WHERE TO SHOOT FROM lists a
            firing spot for an enemy of its own set, the spots of the other set's enemies are removed from its reader,
            so it drives to its own set's quickest spot; when no own-set spot is listed, it reads every spot. It still
            takes every clear shot at any enemy, follows DANGER and RIGHT NOW, and never holds fire for an enemy.
  pf-XY     priority by field: the same, but the other set's spots are removed whenever any enemy of its own set is on
            the field (ENEMIES ON THE FIELD), listed spot or not.
  pfs-XY    priority by field, shots too: pf, and while any enemy of its own set is on the field its reader also loses
            the other set's clear shots in LINES OF FIRE (shown as steel, as A10's letter readers do), so it fires at
            the other set only by DANGER, RIGHT NOW, a bullet already in flight, or once its own set is off the field.
            Still no rule that holds fire for an enemy.
  X, Y in {A, B}: matched pairings AB and BA (the tanks prefer different sets); doubled pairings AA and BB (both
  prefer the same set). No enemy is ever nobody's job: every tank shoots every enemy in its line and drives to the
  other set when its own set gives it nothing to drive to (pr) or is not on the field (pf).
  half-XY, par-XY, sh-XY, sdp-XY, sp-XY   (added for Amendment 3, Tue 15 Dec 2026) A10's five practice splits, played
            by A10's own player code unchanged (results/2026-12-13-team-positive-control/tools/pc_teams.py, players()):
            soft halves, soft letters, strict halves, strict letters that still fire on dodges, strict letters. Their
            rows carry hidden_turns and turns_read as 0 (A10's players do not count them). The teams above are unchanged.

Usage: fc_teams.py RUNS_DIR OUT_JSONL TEAMS MAPS VARIATIONS ALLOWED
  TEAMS like heed,pr-AB; MAPS like 1-35; VARIATIONS like 40-42; ALLOWED the variations this call may play (any other is
  refused before a game). One game at a time, in this process. Each row carries its replay check (empty when exact).
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "results/2026-12-13-team-positive-control/tools"))
import pc_teams as PC  # noqa: E402  (A10's helpers: November's script loader, the letter sets)

SPOT_ENEMY = re.compile(r"^\s+Enemy ([A-Z]+) \(")


def own_and_other_spots(TP, lines, own):
    """(own-set spot lines present?, indexes of the other set's spot lines) in WHERE TO SHOOT FROM."""
    b = TP.section_bounds(lines, "WHERE TO SHOOT FROM")
    has_own, other = False, []
    if b:
        for i in range(b[0] + 1, b[1]):
            if m := SPOT_ENEMY.match(lines[i]):
                if PC.parity_of(m.group(1)) == own:
                    has_own = True
                else:
                    other.append(i)
    return has_own, other


def own_on_field(TP, lines, own):
    b = TP.section_bounds(lines, "ENEMIES ON THE FIELD")
    if b:
        for line in lines[b[0] + 1:b[1]]:
            if (m := PC.LETTER.match(line)) and PC.parity_of(m.group(1)) == own:
                return True
    return False


def make_priority(TP):
    class Priority(TP.Script):
        """The heeding script with a priority for one set of enemies in where it drives (see the module docstring)."""

        def __init__(self, rule, own, slot):
            super().__init__("heed", slot)
            self.rule, self.own = rule, own

        def filter(self, user):
            lines = user.split("\n")
            has_own, other = own_and_other_spots(TP, lines, self.own)
            hide = has_own if self.rule == "pr" else own_on_field(TP, lines, self.own)
            self.turns = getattr(self, "turns", 0) + 1
            shots = []
            if hide and self.rule == "pfs":
                lof = TP.section_bounds(lines, "LINES OF FIRE")
                if lof:
                    for i in range(lof[0] + 1, lof[1]):
                        if (m := TP.LOF_LINE.match(lines[i])) and (e := PC.LOF_ENEMY.match(m.group(4))) \
                                and PC.parity_of(e.group(1)) != self.own:
                            shots.append(i)
            if not hide or not (other or shots):
                return user
            self.hidden = getattr(self, "hidden", 0) + 1
            drop = set(other)
            out = []
            for i, l in enumerate(lines):
                if i in drop:
                    continue
                if i in shots:
                    m = TP.LOF_LINE.match(l)
                    l = f"{m.group(1)}{m.group(2)}{m.group(3)}steel at 0.0 cells"
                out.append(l)
            return "\n".join(out)

        def decide(self, system, user):
            # LINES OF FIRE is untouched, so the heeding rule (read from the same text) is November's.
            return super().decide(system, self.filter(user))

    return Priority


def players(team):
    TP = PC.tp()
    if team == "heed":
        return TP.Script("heed", 0), TP.Script("heed", 1)
    if m := re.fullmatch(r"(pr|pf|pfs)-([AB])([AB])", team):
        P = make_priority(TP)
        a, b = P(m.group(1), m.group(2), 0), P(m.group(1), m.group(3), 1)
        a.model, b.model = f"script-{m.group(1)}-{m.group(2)}", f"script-{m.group(1)}-{m.group(3)}"
        return a, b
    if re.fullmatch(r"(half|sh)-[LR][LR]|(par|sdp|sp)-[AB][AB]", team):
        return PC.players(team)  # A10's players, unchanged (Amendment 3)
    raise SystemExit(f"unknown team {team!r}")


def play(runs, team, stage, seed):
    from battle_city_bench.llm.replay import verify_log
    from battle_city_bench.llm.run import run_episode
    p1, p2 = players(team)
    log = Path(runs) / f"team-{team}_none_turn_stage{stage}_seed{seed}.jsonl"
    if log.exists():
        raise SystemExit(f"{log} exists; every game is played once into an empty folder")
    s = run_episode(p1, p2=p2, stage=str(stage), seed=seed, decision_ticks=30, max_seconds=180, assist=True,
                    log_path=log, log_prompts=False, progress_every=0)
    p2s = s.get("p2") or {}
    return {"team": team, "stage": stage, "seed": seed, "result": s["result"],
            "kills_p1": sum(s["kills"].values()), "kills_p2": sum(p2s.get("kills", {}).values()),
            "lives_lost_p1": s.get("deaths"), "lives_lost_p2": p2s.get("deaths"),
            "game_seconds": s.get("game_seconds"), "turns": s.get("turns"),
            "hidden_turns": [getattr(p, "hidden", 0) for p in (p1, p2)], "turns_read": [getattr(p, "turns", 0) for p in (p1, p2)],
            "replay_problems": verify_log(log), "log": log.name}


def main(argv):
    runs, out, teams, maps, variations, allowed = argv[:6]
    teams = teams.split(",")
    maps, variations, allowed = PC.numbers(maps), PC.numbers(variations), set(PC.numbers(allowed))
    if bad := sorted(set(variations) - allowed):
        raise SystemExit(f"variations {bad} are not allowed here (allowed: {sorted(allowed)}); no game played")
    for t in teams:
        players(t)
    Path(runs).mkdir(parents=True, exist_ok=True)
    n_bad = 0
    with open(out, "a", encoding="utf-8") as f:
        for t in teams:
            won = n = 0
            for v in variations:
                for m in maps:
                    r = play(runs, t, m, v)
                    f.write(json.dumps(r) + "\n")
                    f.flush()
                    won += r["result"] == "won"
                    n += 1
                    n_bad += bool(r["replay_problems"])
            print(f"{t}: {n} games, {won} won", flush=True)
    print(f"replay problems in {n_bad} games", flush=True)
    return 1 if n_bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
