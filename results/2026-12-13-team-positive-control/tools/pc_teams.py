"""A10, the positive control for team wins: the scripted teams (free; no model; plan: ../plan.md).

Every player is November's heeding script (results/2026-11-14-team-fixes/tools/team_pairs.py, Script: the careful hint
follower that holds fire when LINES OF FIRE names its teammate first in a way its bullet could leave), played by the same
run_episode call as the paper's team games (two tanks, turn mode, 30 frames an answer, 180 s, hints on).

Teams (P1 first, P2 second):
  heed      both tanks cover the whole board (November's heeding team, unchanged).
  half-XY   each tank covers one half of the board, X for P1 and Y for P2 (L: enemies in columns under 13; R: 13 and
            over). This is November's splitting script (Script("split", slot)), whose reader hides the clear shots
            (LINES OF FIRE) and the firing spots (WHERE TO SHOOT FROM) of enemies on the other half; dodges and RIGHT NOW
            are not hidden. Script("split", 0) covers L and Script("split", 1) covers R in either seat, so half-LR is
            November's splitting team exactly, and half-RL, half-LL and half-RR use the same two readers in other seats.
            Both tanks keep November's model name script-split, so the identity gate's half-LR games are the counted
            half-LR's players exactly; which half each seat covers is fixed by the team code (a test checks it). The
            counted design's soft-split test (H, outside the Holm family) plays all four.
  par-XY    each tank hunts one set of enemies by their letter (the turn text letters enemies A, B, C ... in the order
            they first appear in a turn text; role A: A, C, E, ...; role B: B, D, F, ...): the splitting reader,
            hiding the other set's clear shots and firing spots instead of the other half's. Dodges, RIGHT NOW and the
            turret fallback are not changed. Model names script-parity-A and script-parity-B. Practice only.
  sp-XY     the counted design's teams, strict letter specialists: par-XY that also never fires when LINES OF FIRE names
            an enemy of the other set first in a way its bullet could leave (November's heeding rule, applied to those
            enemies as well as to the teammate; the plan's "Held: not mine."). So a tank never fires when an enemy of
            the other set is first in its line; it still destroys enemies of the other set that drive into its fire
            (a bullet fired at its own set, or one already in flight) and with a grenade. In practice these were not
            rare: on practice variation 26 the doubled pairings destroyed 4.17 enemies a game of the set nobody hunts,
            against 5.69 of the hunted set. Model names
            script-strict-parity-A and script-strict-parity-B.
  sh-XY, sdp-XY   practice only: the same strict rule on half-XY (sh), and sp except on answers that are a dodge or a
            RIGHT NOW order (sdp).
  ff        the heeding team, except that a tank whose answer is not a dodge or a RIGHT NOW order turns to its teammate
            and fires whenever LINES OF FIRE names its teammate first (a hit freezes the teammate for 1 s). A deliberately
            harmful team: the counted design's negative-direction control (C2), against heed.

Usage: pc_teams.py RUNS_DIR OUT_JSONL TEAMS MAPS VARIATIONS ALLOWED [--prompts] [--workers N]
  TEAMS like heed,half-LR,half-RL; MAPS like 1-35 or 3,7; VARIATIONS like 26 or 26,27; ALLOWED is the list of variations
  this call may play (the job passes its own), and any other variation is refused before a game is played.
Writes team-<team>_none_turn_stage<m>_seed<v>.jsonl in RUNS_DIR (as run_episode names them for these settings) and one
row a game in OUT_JSONL, each with its replay check (replay.verify_log: the list of problems, empty when exact).
"""
import importlib.util
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TP_PATH = ROOT / "results/2026-11-14-team-fixes/tools/team_pairs.py"
_TP = None
HALVES = {"L": 0, "R": 1}
LETTER = re.compile(r"^\s+([A-Z]+): \w+, \d+ hp,")
LOF_ENEMY = re.compile(r"enemy ([A-Z]+) ")
SPOT_ENEMY = re.compile(r"\s+Enemy ([A-Z]+) \(")


def tp():
    global _TP
    if _TP is None:
        spec = importlib.util.spec_from_file_location("team_pairs", TP_PATH)
        _TP = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(_TP)
    return _TP


def numbers(text):
    out = []
    for part in str(text).split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b) + 1)) if b else [int(a)]
    return out


def parity_of(letter):
    """'A' for the 1st, 3rd, 5th ... enemy to enter (A, C, E, ...), 'B' for the 2nd, 4th, ... (B, D, F, ...)."""
    return "A" if (ord(letter[-1]) - ord("A")) % 2 == 0 else "B"


def make_parity(TP):
    class ParityScript(TP.Script):
        """The splitting script, hiding enemies by letter instead of by half."""

        def __init__(self, parity):
            super().__init__("split", 0)
            self.parity = parity

        def hide_other_half(self, text):
            lines = text.split("\n")
            other = set()
            b = TP.section_bounds(lines, "ENEMIES ON THE FIELD")
            if b:
                for line in lines[b[0] + 1:b[1]]:
                    if (m := LETTER.match(line)) and parity_of(m.group(1)) != self.parity:
                        other.add(m.group(1))
            lof = TP.section_bounds(lines, "LINES OF FIRE")
            spot = TP.section_bounds(lines, "WHERE TO SHOOT FROM")
            out = []
            for i, line in enumerate(lines):
                if lof and lof[0] < i < lof[1] and (m := TP.LOF_LINE.match(line)):
                    if (e := LOF_ENEMY.match(m.group(4))) and e.group(1) in other:
                        line = f"{m.group(1)}{m.group(2)}{m.group(3)}steel at 0.0 cells"
                if spot and spot[0] < i < spot[1] and (e := SPOT_ENEMY.match(line)) and e.group(1) in other:
                    continue
                out.append(line)
            return "\n".join(out)

    return ParityScript


def make_ff(TP):
    from battle_city_bench.llm.claude import Decision

    class FriendlyFireScript(TP.Script):
        """The heeding script, but it turns to its teammate and fires whenever LINES OF FIRE names the teammate first,
        unless its answer is a dodge or a RIGHT NOW order."""

        def __init__(self, slot):
            super().__init__("heed", slot)

        def decide(self, system, user):
            d = super().decide(system, user)
            if (d.plan or "").startswith(("Dodge.", "Right now.")):
                return d
            b = TP.section_bounds(user.split("\n"), "LINES OF FIRE")
            ways = []
            if b:
                for line in user.split("\n")[b[0] + 1:b[1]]:
                    if (m := TP.LOF_LINE.match(line)) and m.group(4).startswith("YOUR TEAMMATE"):
                        ways.append(m.group(2))
            if not ways:
                return d
            f = re.search(r"YOU \(P[12]\): row [0-9.]+, col [0-9.]+, facing (up|down|left|right)", user)
            way = f.group(1) if f and f.group(1) in ways else ways[0]
            move = "stop" if f and f.group(1) == way else f"face_{way}"
            return Decision(move, True, "Teammate.")

    return FriendlyFireScript


def others_on_field(TP, user, rule, own):
    """The letters of the enemies on the field outside this tank's set: rule 'half' (own 0: columns under 13, own 1: 13
    and over, as the splitting script reads them) or 'par' (own 'A' or 'B', by parity_of)."""
    lines = user.split("\n")
    b = TP.section_bounds(lines, "ENEMIES ON THE FIELD")
    out = set()
    if b:
        for line in lines[b[0] + 1:b[1]]:
            if rule == "half" and (m := TP.ENEMY_FIELD.match(line)):
                col = float(m.group(2))
                if (col < 13) != (own == 0):
                    out.add(m.group(1))
            elif rule == "par" and (m := LETTER.match(line)) and parity_of(m.group(1)) != own:
                out.add(m.group(1))
    return out


def ways_out(user, d):
    """Every way a bullet fired with this answer could leave: as November's heeding rule counts them (the way the tank
    faces now, the way it turns to, the way it drives, the way it faces after the drive)."""
    f = re.search(r"YOU \(P[12]\): row [0-9.]+, col [0-9.]+, facing (up|down|left|right)", user)
    ways = {f.group(1)} if f else set()
    mv = d.move or "stop"
    if mv.startswith("face_"):
        ways.add(mv[5:])
    if mv in ("up", "down", "left", "right"):
        ways.add(mv)
    if d.then_face:
        ways.add(d.then_face)
    return ways


def make_strict(TP):
    Parity = make_parity(TP)

    def strict(base):
        class Strict(base):
            """A specialist that hunts only its own set of enemies: the reader of its base hides the other set's shots
            and firing spots, and it never fires when LINES OF FIRE names an enemy of the other set first in a way its
            bullet could leave (the heeding rule, applied to those enemies as well as to the teammate). It still
            destroys enemies of the other set that drive into its fire."""

            def decide(self, system, user):
                d = super().decide(system, user)
                if not d.fire or (getattr(self, "defend", False) and (d.plan or "").startswith(("Dodge.", "Right now."))):
                    return d
                other = others_on_field(TP, user, self.rule, self.own)
                b = TP.section_bounds(user.split("\n"), "LINES OF FIRE")
                lof = {}
                if b:
                    for line in user.split("\n")[b[0] + 1:b[1]]:
                        if m := TP.LOF_LINE.match(line):
                            lof[m.group(2)] = m.group(4)
                for w in sorted(ways_out(user, d)):
                    e = LOF_ENEMY.match(lof.get(w, ""))
                    if e and e.group(1) in other:
                        d.fire = False
                        d.plan = (d.plan or "") + " Held: not mine."
                        break
                return d

        return Strict

    class StrictHalf(strict(TP.Script)):
        def __init__(self, half):
            super().__init__("split", HALVES[half])
            self.rule, self.own = "half", HALVES[half]

    class StrictParity(strict(Parity)):
        def __init__(self, parity):
            super().__init__(parity)
            self.rule, self.own = "par", parity

    return StrictHalf, StrictParity


def players(team):
    """(P1, P2) for a team code. heed and half keep November's model names ("script-heed", "script-split")."""
    TP = tp()
    if team == "heed":
        return TP.Script("heed", 0), TP.Script("heed", 1)
    if (m := re.fullmatch(r"half-([LR])([LR])", team)):
        return TP.Script("split", HALVES[m.group(1)]), TP.Script("split", HALVES[m.group(2)])
    if (m := re.fullmatch(r"par-([AB])([AB])", team)):
        P = make_parity(TP)
        a, b = P(m.group(1)), P(m.group(2))
        a.model, b.model = f"script-parity-{m.group(1)}", f"script-parity-{m.group(2)}"
        return a, b
    if (m := re.fullmatch(r"(sh|sp|sdp)-([LRAB])([LRAB])", team)):
        SH, SP = make_strict(TP)
        cls, ok = (SH, "LR") if m.group(1) == "sh" else (SP, "AB")
        if m.group(2) not in ok or m.group(3) not in ok:
            raise SystemExit(f"unknown team {team!r}")
        a, b = cls(m.group(2)), cls(m.group(3))
        name = {"sh": "script-strict-half", "sp": "script-strict-parity", "sdp": "script-strict-parity-defend"}[m.group(1)]
        a.model, b.model = f"{name}-{m.group(2)}", f"{name}-{m.group(3)}"
        a.defend = b.defend = m.group(1) == "sdp"
        return a, b
    if team == "ff":
        F = make_ff(TP)
        a, b = F(0), F(1)
        a.model = b.model = "script-ff"
        return a, b
    raise SystemExit(f"unknown team {team!r}")


def log_name(team, stage, seed):
    return f"team-{team}_none_turn_stage{stage}_seed{seed}.jsonl"


def play(job):
    root, runs, team, stage, seed, prompts = job
    sys.path.insert(0, str(Path(root) / "python"))
    from battle_city_bench.llm.replay import verify_log
    from battle_city_bench.llm.run import run_episode
    p1, p2 = players(team)
    log = Path(runs) / log_name(team, stage, seed)
    if log.exists():
        raise SystemExit(f"{log} exists; every game is played once into an empty folder")
    s = run_episode(p1, p2=p2, stage=str(stage), seed=seed, decision_ticks=30, max_seconds=180, assist=True,
                    log_path=log, log_prompts=prompts, progress_every=0)
    p2s = s.get("p2") or {}
    return {"team": team, "stage": stage, "seed": seed, "result": s["result"],
            "kills_p1": sum(s["kills"].values()), "kills_p2": sum(p2s.get("kills", {}).values()),
            "lives_lost_p1": s.get("deaths"), "lives_lost_p2": p2s.get("deaths"),
            "game_seconds": s.get("game_seconds"), "turns": s.get("turns"),
            "replay_problems": verify_log(log), "log": log.name}


def main(argv):
    import argparse
    # This repository's python/ first, before the team codes are checked below (the ff player imports Decision), so this
    # process and every game load this folder's code even when the job runs from a pinned clone (plan section 9).
    sys.path.insert(0, str(ROOT / "python"))
    ap = argparse.ArgumentParser()
    for name in ("runs", "out", "teams", "maps", "variations", "allowed"):
        ap.add_argument(name)
    ap.add_argument("--prompts", action="store_true")
    ap.add_argument("--workers", type=int, default=1)
    a = ap.parse_args(argv)
    runs, out, teams = Path(a.runs), Path(a.out), a.teams.split(",")
    maps, variations, allowed = numbers(a.maps), numbers(a.variations), set(numbers(a.allowed))
    bad = sorted(set(variations) - allowed)
    if bad:
        raise SystemExit(f"variations {bad} are not allowed here (allowed: {sorted(allowed)}); no game played")
    for t in teams:
        players(t)  # unknown team codes stop here, before any game
    runs.mkdir(parents=True, exist_ok=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    jobs = [(str(ROOT), str(runs), t, m, v, a.prompts) for t in teams for v in variations for m in maps]
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        rows = list(pool.map(play, jobs))
    with open(out, "a", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    bad_replay = [r["log"] for r in rows if r["replay_problems"]]
    for t in teams:
        rs = [r for r in rows if r["team"] == t]
        print(f"{t}: {len(rs)} games, {sum(r['result'] == 'won' for r in rs)} won, "
              f"{sum(r['result'] == 'eagle' for r in rs)} base lost, {sum(r['result'] == 'dead' for r in rs)} both out, "
              f"{sum(r['result'] == 'timeout' for r in rs)} time; team kills a game "
              f"{sum(r['kills_p1'] + r['kills_p2'] for r in rs) / max(len(rs), 1):.2f}", flush=True)
    print(f"replay problems in {len(bad_replay)} games{': ' + ', '.join(bad_replay[:5]) if bad_replay else ''}", flush=True)
    return 1 if bad_replay else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
