"""The scripted teams of the partial-view positive control (A3a), and the runner that plays one arm. Free: script players
only, no model, no API call. Design: research_notes/partial_view_plan_2026-12-07.md, sections 3 ("How the message channel
carries sightings for scripts", "Log fields added"), 5 (the teams, the reader, the exploring step) and 6 (the arms).

Every team is built on the heeding scripts (results/2026-11-14-team-fixes/tools/team_pairs.py, "heed": the careful hint
follower "hint-safe" of results/2026-11-04-baselines/tools/play_baselines.py, which never fires when LINES OF FIRE names its
teammate first in a way its bullet could leave). They play prompt 1.2-pv-talk through a subclass (TeamScript) that is
marked `scripted`, takes the talk answer format, and returns its answer as JSON in `raw` with the message in it. Both
tanks of a team run the same code; the teams differ only in what the channel carries:

  share           every enemy in its own ENEMIES IN YOUR VIEW list: "seen: C row 3.0 col 12.5 down; F row 10.0 col 4.0
                  left" (letters, positions and facings as the text gives them), or "" when it sees none.
  none            always "" (the reference team).
  scrambled       the message the share team's same-slot tank wrote 10 turns later in a donor game (a share game on the
                  same map, another variation, the same view), with every enemy letter moved one place on (A -> B, ...,
                  T -> A); "" once the donor game has ended. The fallback rule, fixed in advance, is 20 turns and two
                  places (--scramble 20,2).
  share-trusting  the share sender with the trusting reader (the secondary arms PT and FT).
  heed            the heeding scripts themselves with the switch off (prompt v1.2, no talk), as
                  results/2026-11-15-haiku-team-power/tools/heed_pairs.py plays them: test 28's comparison.

The reader keeps the careful hint follower's steps in their order and adds two (section 5):
  1-4. a way out of an incoming bullet; the first RIGHT NOW item that says what to do; a clear shot; the quickest firing
       spot (the follower's own steps, unchanged).
  5.   A sighting outside its view, only when the follower's answer would be "Power-up." or "Turret." and the YOU line
       shows the tank on the field. It reads the teammate's message sent the turn before (TEAM TALK), skips every
       sighting whose letter is in its own ENEMIES IN YOUR VIEW list, finds on the turn text's MAP the shortest path of
       1-cell steps for a 2 x 2 tank to any position from which the sighting's box would overlap its window, takes the
       shortest (ties: the earlier letter) and drives the path's first straight leg, capped at DRIVING's free distance
       and stopped 0.1 cells short of a "DANGER after X cells" (skipped if under 0.5 cells). Plan: "Sighting C."
       The trusting reader acts on every sighting, also on enemies it sees itself, and its goal is a 4-cell window
       around it (the smallest candidate size).
  6.   the first leg of a power-up route (the follower's own step).
  7.   Exploring, the same for every team: when the answer so far is the turret answer, the tank is on the field, THE
       STAGE SO FAR shows an enemy on the field and the YOUR VIEW line shows that the tank sees none of them, it drives
       the first leg of the shortest path toward the nearest enemy entry point (row 0; the columns the rules state)
       whose 2 x 2 box is outside its window, with the goal, cap and careful rule of step 5. Plan: "Exploring."
  8.   the turret answer (face up and fire), as before.
When neither added step acts, the answer is the heeding script's own, so in the full view (where every enemy on the field
is in view) every team plays exactly the heeding scripts' actions (tests 22 and 28).

Map reading (the plan's test 30): blocked are # + @ ~ X, the bullet mark *, the appearing-tank mark o, the eagle's cells
(from the EAGLE line) and the map edge; E blocks only at the eagle's cells (elsewhere it is enemy E); tank letters,
facing arrows and power-up marks do not block. A text the reader cannot parse raises an error, so the game ends as
"error" and the run reports it (a parse failure is a validity failure, section 6).

Usage (a frozen copy of the code for counted games, as for the earlier script teams):
  pv_teams.py --code CODE_PYTHON_DIR --runs RUNS_DIR --out ROWS.jsonl --team share --view 6 --maps 1-35 --variations 1-3
              [--workers 8] [--prompts] [--donors DIR] [--scramble 10,1] [--donor-variation V] [--max-turns N]
  --view is the window in cells (4, 6, 8, 10, or 26 for the full view), or "off" with --team heed. Logs are named
  pv-<team>_r<R>_stage<m>_seed<v>.jsonl (pv-heed_off_... for the heeding scripts) in RUNS_DIR; one row a game goes to
  ROWS.jsonl. The scrambled team reads its donor games from --donors (the share games of the same view): variation v in
  1-3 takes v + 1 (3 takes 1), v in 14-16 takes v - 13; other variations (dry runs) need --donor-variation.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import re
import sys
from collections import deque
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

TEAM_PAIRS = Path(__file__).resolve().parents[2] / "2026-11-14-team-fixes" / "tools" / "team_pairs.py"
_spec = importlib.util.spec_from_file_location("team_pairs", TEAM_PAIRS)
TP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TP)

TEAMS = ("share", "none", "scrambled", "share-trusting")
HEED = "heed"
SCRAMBLES = ((10, 1), (20, 2))  # (turns later, letters moved on): the rule, then the fallback fixed in advance
PRACTICE_VARIATIONS = (1, 2, 3)
TEST_VARIATIONS = (14, 15, 16)
GAME_RESULTS = ("won", "eagle", "dead", "timeout")  # anything else (error, invalid, stopped) is a validity failure
DIRS = ("up", "down", "left", "right")
STEP = {"up": (-1, 0), "down": (1, 0), "left": (0, -1), "right": (0, 1)}
BLOCKED = frozenset("#+@~X*o")  # brick, partly destroyed brick, steel, water, destroyed eagle, bullet, tank appearing
TANK = 2  # a tank, a power-up and an entry point are 2 x 2 cells
CAREFUL_MIN = 0.5  # the careful rule: a drive under half a cell is skipped
SHORT_OF_DANGER = 0.1  # stop this far short of a line of fire DRIVING warns about

TURN_LINE = re.compile(r"^TURN (\d+) - ")
YOU_LINE = re.compile(r"^YOU \(P[12]\): (.*)$", re.M)
YOU_ON_FIELD = re.compile(r"^row ([0-9.]+), col ([0-9.]+), facing (up|down|left|right) - ")
VIEW_LINE = re.compile(r"^YOUR VIEW: (?:the whole map|rows ([0-9.]+)-([0-9.]+), cols ([0-9.]+)-([0-9.]+) \(everything "
                       r"within (\d+) cells of (?:your tank|your start position)\))\. (.+)$", re.M)
VIEW_COUNTS = (
    (re.compile(r"No enemy is on the field\."), lambda m: (0, 0)),
    (re.compile(r"You see (\d+) of the (\d+) enem(?:y|ies) on the field\."), lambda m: (int(m[1]), int(m[2]))),
    (re.compile(r"You see all (\d+) enemies on the field\."), lambda m: (int(m[1]), int(m[1]))),
    (re.compile(r"You see the 1 enemy on the field\."), lambda m: (1, 1)),
)
STAGE_LINE = re.compile(r"^  Enemy tanks: \d+ of \d+ destroyed \([^)]*\); (\d+) on the field \(you see (\d+)\)", re.M)
EAGLE_LINE = re.compile(r"^EAGLE: row ([0-9.]+), col ([0-9.]+) \(2 x 2 cells\)", re.M)
ENEMY_LINE = re.compile(r"^  ([A-Z]+): \w+, \d+ hp, row ([0-9.]+), col ([0-9.]+), facing (up|down|left|right)")
SIGHTING = re.compile(r"([A-Z]+) row ([0-9]+\.[0-9]) col ([0-9]+\.[0-9]) (up|down|left|right)")
MESSAGE = re.compile(rf"^seen: {SIGHTING.pattern}(?:; {SIGHTING.pattern})*$")
TALK_LINE = re.compile(r'^  turn (\d+), (you|teammate): "(.*)"$')
DRIVE_LINE = re.compile(r"^  (up|down|left|right)\s+-> (?:([0-9.]+) cells free|blocked right in front of you)(.*)$")
DANGER_AFTER = re.compile(r"DANGER after ([0-9.]+) cells")
ENTRY_COLS = re.compile(r"They enter at the top edge \(cols (\d+), (\d+) and (\d+)\)")
MAP_HEADING = "MAP (rows down the left, cols across the top;"


def whole_cell(v: float) -> int:
    """The cell the map draws a position in (the text's own rounding, JavaScript Math.round)."""
    return math.floor(v + 0.5)


def section(lines: list[str], heading: str) -> list[str] | None:
    """The lines under the first line that starts with `heading`, up to the next blank line; None if there is none."""
    for i, line in enumerate(lines):
        if line.startswith(heading):
            out = []
            for rest in lines[i + 1:]:
                if not rest.strip():
                    break
                out.append(rest)
            return out
    return None


def parse_message(message: str) -> list[tuple[str, float, float, str]]:
    """A share message's sightings (letter, row, col, facing); "" has none. Anything else is a parse failure."""
    if message == "":
        return []
    if not MESSAGE.match(message):
        raise ValueError(f"not a share message: {message!r}")
    return [(m[1], float(m[2]), float(m[3]), m[4]) for m in SIGHTING.finditer(message[len("seen: "):])]


def share_message(enemies: list[tuple[str, str, str, str]]) -> str:
    """Section 5's share sender: every enemy in its own view, as the text gives it; "" when it sees none."""
    return "seen: " + "; ".join(f"{l} row {r} col {c} {d}" for l, r, c, d in enemies) if enemies else ""


def shift_letters(message: str, places: int, letters: int = 20) -> str:
    """A share message with every enemy letter moved `places` on among the first `letters` letters (A -> B, ...,
    T -> A for one place): the scrambled team's change to its donor's messages."""
    parse_message(message)

    def moved(m: re.Match) -> str:
        n = ord(m[2]) - ord("A") if len(m[2]) == 1 else -1
        if not 0 <= n < letters:
            raise ValueError(f"enemy letter {m[2]!r} is outside A-{chr(ord('A') + letters - 1)}")
        return f"{m[1]}{chr(ord('A') + (n + places) % letters)}{m[3]}"

    return re.sub(r"(seen: |; )([A-Z]+)( row )", moved, message)


def overlaps_window(box_row: float, box_col: float, row: float, col: float, cells: int) -> bool:
    """Whether a 2 x 2 box at (box_row, box_col) overlaps, by more than a touch, the window `cells` cells beyond a tank
    at (row, col) on each side (the plan's section 2), all in cells."""
    return (box_row < row + TANK + cells and row - cells < box_row + TANK
            and box_col < col + TANK + cells and col - cells < box_col + TANK)


class TurnText:
    """What the scripts read from one partial-view turn text (prompt 1.2-pv-talk, either view). Raises on anything it
    cannot parse."""

    def __init__(self, user: str) -> None:
        from battle_city_bench.llm.prompt import FULL_VIEW_CELLS, MAP_CELLS
        lines = user.split("\n")
        if not (m := TURN_LINE.match(lines[0])):
            raise ValueError("no TURN line")
        self.turn = int(m[1])
        if not (m := YOU_LINE.search(user)):
            raise ValueError("no YOU line")
        you = YOU_ON_FIELD.match(m[1])
        self.on_field = you is not None  # not destroyed, not reappearing
        if you:
            self.row, self.col, self.facing = float(you[1]), float(you[2]), you[3]
        if not (v := VIEW_LINE.search(user)):
            raise ValueError("no YOUR VIEW line: the team scripts read partial-view texts only")
        if v[5] is None:
            self.cells, self.window = FULL_VIEW_CELLS, (0.0, float(MAP_CELLS), 0.0, float(MAP_CELLS))
        else:
            self.cells, self.window = int(v[5]), (float(v[1]), float(v[2]), float(v[3]), float(v[4]))
        counts = [f(c) for pattern, f in VIEW_COUNTS if (c := pattern.fullmatch(v[6]))]
        if len(counts) != 1:
            raise ValueError(f"the YOUR VIEW line's count is not one of the known sentences: {v[6]!r}")
        self.seen_count, self.field_count = counts[0]
        if not (s := STAGE_LINE.search(user)) or (int(s[1]), int(s[2])) != (self.field_count, self.seen_count):
            raise ValueError("THE STAGE SO FAR does not give the YOUR VIEW line's counts")
        listed = section(lines, "ENEMIES IN YOUR VIEW:")
        if listed is None:
            raise ValueError("no ENEMIES IN YOUR VIEW list")
        self.enemies = [(e[1], e[2], e[3], e[4]) for line in listed if (e := ENEMY_LINE.match(line))]
        if len(self.enemies) != self.seen_count:
            raise ValueError("ENEMIES IN YOUR VIEW does not list the enemies the YOUR VIEW line counts")
        if not (e := EAGLE_LINE.search(user)):
            raise ValueError("no EAGLE line")
        er, ec = whole_cell(float(e[1])), whole_cell(float(e[2]))
        self.eagle = {(er + i, ec + j) for i in range(TANK) for j in range(TANK)}
        rows = section(lines, MAP_HEADING)
        if rows is None or len(rows) != MAP_CELLS + 2 or any(
                len(row) != MAP_CELLS + 4 or row[:4] != f"{r:2d}  " for r, row in enumerate(rows[2:])):
            raise ValueError("the MAP is not 26 rows of 26 cells")
        self.grid = [row[4:] for row in rows[2:]]
        self.drives: dict[str, tuple[float, float | None]] = {}
        if self.on_field:
            driving = section(lines, "DRIVING (")
            for line in driving or []:
                if d := DRIVE_LINE.match(line):
                    danger = DANGER_AFTER.search(d[3])
                    self.drives[d[1]] = (float(d[2]) if d[2] else 0.0, float(danger[1]) if danger else None)
            if set(self.drives) != set(DIRS):
                raise ValueError("DRIVING does not give all four directions")
        talk = [line for line in lines if line.startswith("TEAM TALK")]
        if len(talk) != 1:
            raise ValueError("no TEAM TALK: the team scripts play prompt 1.2-pv-talk")
        self.talk = []
        if talk[0] != "TEAM TALK: nothing said yet.":
            for line in section(lines, "TEAM TALK (oldest first):") or []:
                if not (t := TALK_LINE.match(line)):
                    raise ValueError(f"a TEAM TALK line that does not parse: {line!r}")
                self.talk.append((int(t[1]), t[2], t[3]))

    def message_from_teammate(self, turn: int) -> str:
        """The teammate's message sent at `turn` ("" if it said nothing then; TEAM TALK leaves out empty messages)."""
        said = [text for sent, who, text in self.talk if sent == turn and who == "teammate"]
        return said[0] if said else ""

    def free(self, r: int, c: int) -> bool:
        """Whether a 2 x 2 tank fits with its top-left corner at cell (r, c)."""
        if not (0 <= r <= len(self.grid) - TANK and 0 <= c <= len(self.grid) - TANK):
            return False
        return all(self.grid[r + i][c + j] not in BLOCKED and (r + i, c + j) not in self.eagle
                   for i in range(TANK) for j in range(TANK))

    def path(self, box_row: float, box_col: float, cells: int) -> list[str] | None:
        """The shortest path of 1-cell steps (directions; neighbours tried up, down, left, right) from the tank's cell to
        any position from which a 2 x 2 box at (box_row, box_col) would overlap a window of `cells` cells; [] when the
        tank's own cell is one already; None when no position can be reached."""
        top = len(self.grid) - TANK
        start = (min(max(whole_cell(self.row), 0), top), min(max(whole_cell(self.col), 0), top))
        if overlaps_window(box_row, box_col, *start, cells):
            return []
        came: dict[tuple[int, int], tuple[tuple[int, int], str] | None] = {start: None}
        queue = deque([start])
        while queue:
            at = queue.popleft()
            for d in DIRS:
                nxt = (at[0] + STEP[d][0], at[1] + STEP[d][1])
                if nxt in came or not self.free(*nxt):
                    continue
                came[nxt] = (at, d)
                if overlaps_window(box_row, box_col, *nxt, cells):
                    steps = []
                    while came[nxt] is not None:
                        nxt, d = came[nxt]
                        steps.append(d)
                    return steps[::-1]
                queue.append(nxt)
        return None

    def leg(self, steps: list[str]) -> float | None:
        """How far to drive for the path's first straight leg, from where the tank is to the leg's end, capped at
        DRIVING's free distance and stopped SHORT_OF_DANGER short of the first line of fire DRIVING names on the way;
        None if that is under CAREFUL_MIN cells (the careful rule)."""
        d = steps[0]
        k = next((i for i, s in enumerate(steps) if s != d), len(steps))
        exact = self.row if d in ("up", "down") else self.col
        end = whole_cell(exact) + k * (STEP[d][0] + STEP[d][1])
        cells = abs(end - exact)
        free, danger = self.drives[d]
        cells = min(cells, free)
        if danger is not None and danger < cells:
            cells = danger - SHORT_OF_DANGER
        cells = round(cells, 1)
        return cells if cells >= CAREFUL_MIN - 1e-9 else None


def entry_columns(rules: str) -> tuple[int, ...]:
    """The enemy entry points' columns, as the rules text states them (row 0)."""
    if not (m := ENTRY_COLS.search(rules)):
        raise ValueError("the rules text does not state the enemy entry points")
    return tuple(int(c) for c in m.groups())


def donor_messages(path: Path | str) -> dict[int, tuple[str, str]]:
    """A donor share game's messages: turn -> (P1's, P2's)."""
    records = [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]
    if records[0].get("team") != "share":
        raise ValueError(f"the donor {Path(path).name} is not a share game")
    return {r["turn"]: (r["message"], r["p2"]["message"]) for r in records if r["type"] == "turn"}


def sha256_of(path: Path | str) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class TeamScript(TP.Script):
    """One tank of a partial-view script team (prompt 1.2-pv-talk): the heeding script with the sighting and exploring
    steps of section 5, sending the team's message. Marked `scripted`, so run_episode lets it play the unapproved
    wording; takes the talk answer format (`schema`) and returns its answer as JSON in `raw` with the message."""

    provider = "none"
    scripted = True

    def __init__(self, team: str, slot: int, donor: Path | str | None = None, scramble: tuple[int, int] = SCRAMBLES[0]):
        if team not in TEAMS:
            raise ValueError(f"team must be one of {TEAMS}, not {team!r}")
        super().__init__("heed", slot)
        from battle_city_bench.llm.prompt import TOTAL_ENEMIES, VIEW_CELLS_CANDIDATES
        self.team, self.model, self.schema = team, f"script-pv-{team}", {}
        self.trusting = team == "share-trusting"
        self.trust_cells = min(VIEW_CELLS_CANDIDATES)
        self.letters = TOTAL_ENEMIES
        self.entry: tuple[int, ...] | None = None
        self.counts = {"answers": 0, "sighting": 0, "exploring": 0, "donor_ended": 0}
        self.donor = None
        if team == "scrambled":
            if donor is None or tuple(scramble) not in SCRAMBLES:
                raise ValueError(f"the scrambled team needs a donor game and a scramble rule from {SCRAMBLES}")
            self.offset, self.shift = scramble
            self.donor = donor_messages(donor)
        elif donor is not None:
            raise ValueError("only the scrambled team takes a donor game")

    def message(self, text: TurnText) -> str:
        if self.team == "none":
            return ""
        if self.team == "scrambled":
            sent = self.donor.get(text.turn + self.offset)
            if sent is None:  # the donor game had ended by then
                self.counts["donor_ended"] += 1
                return ""
            return shift_letters(sent[self.slot], self.shift, self.letters)
        return share_message(text.enemies)

    def sighting(self, text: TurnText):
        """Step 5: drive toward a sighting outside the view from the teammate's message of the turn before."""
        from battle_city_bench.llm.claude import Decision
        mine = {e[0] for e in text.enemies}
        reach = self.trust_cells if self.trusting else text.cells
        options = []
        for letter, row, col, _ in parse_message(text.message_from_teammate(text.turn - 1)):
            if letter in mine and not self.trusting:
                continue  # where it can look for itself, it trusts its own view
            steps = text.path(row, col, reach)
            if steps:  # [] means it is already where it would see that box: nothing to drive
                options.append((len(steps), letter, steps))
        for _, letter, steps in sorted(options, key=lambda o: (o[0], o[1])):
            if (cells := text.leg(steps)) is not None:
                return Decision(steps[0], False, f"Sighting {letter}.", cells=cells)
        return None

    def explore(self, text: TurnText):
        """Step 7: toward the nearest enemy entry point whose box is outside the window."""
        from battle_city_bench.llm.claude import Decision
        y0, y1, x0, x1 = text.window
        options = []
        for col in self.entry:
            if 0 < y1 and y0 < TANK and col < x1 and x0 < col + TANK:
                continue  # in its window now
            steps = text.path(0, col, text.cells)
            if steps:
                options.append((len(steps), col, steps))
        for _, col, steps in sorted(options, key=lambda o: (o[0], o[1])):
            if (cells := text.leg(steps)) is not None:
                return Decision(steps[0], False, "Exploring.", cells=cells)
        return None

    def added_steps(self, text: TurnText, user: str):
        """Steps 5 and 7, where they apply; None leaves the heeding script's own answer."""
        if not text.on_field:
            return None
        base = self.careful(user.replace("YOU (P2):", "YOU (P1):")).plan  # steps 1-4 and 6 of the follower
        if base not in ("Power-up.", "Turret."):
            return None
        if (d := self.sighting(text)) is not None:
            self.counts["sighting"] += 1
            return d
        if base == "Turret." and text.field_count >= 1 and text.seen_count == 0 and (d := self.explore(text)) is not None:
            self.counts["exploring"] += 1
            return d
        return None

    def decide(self, system: str, user: str):
        from battle_city_bench.llm.claude import Decision
        if self.entry is None:
            self.entry = entry_columns(system)
        self.counts["answers"] += 1
        text = TurnText(user)
        d = self.added_steps(text, user)
        if d is None:
            d = super().decide(system, user)  # the heeding script's own answer, word for word
        raw = json.dumps({"plan": d.plan, "move": d.move, "fire": d.fire, "cells": d.cells, "then_face": d.then_face,
                          "message": self.message(text)})
        return Decision(d.move, d.fire, d.plan, raw=raw, cells=d.cells, then_face=d.then_face)


# ---- Checks on logs (tests 22, 23 and 28) ----

def records_of(path: Path | str) -> list[dict[str, Any]]:
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def same_actions(log_a: Path | str, log_b: Path | str) -> list[str]:
    """Tests 22 and 28: where two games of the same map and variation differ in what the tanks did (the actions the
    game took, turn by turn), in length or in result. [] when they are the same game."""
    a, b = records_of(log_a), records_of(log_b)
    if (a[0]["stage"], a[0]["seed"]) != (b[0]["stage"], b[0]["seed"]):
        return ["not the same map and variation"]
    ta, tb = [r for r in a if r["type"] == "turn"], [r for r in b if r["type"] == "turn"]
    problems = [f"turn {x['turn']}: {x['actions']} against {y['actions']}" for x, y in zip(ta, tb)
                if x["actions"] != y["actions"] or x["after"] != y["after"]]
    if len(ta) != len(tb):
        problems.append(f"{len(ta)} turns against {len(tb)}")
    if a[-1].get("result") != b[-1].get("result"):
        problems.append(f"result {a[-1].get('result')} against {b[-1].get('result')}")
    return problems


def check_scrambled(log: Path | str, donor: Path | str, letters: int = 20) -> list[str]:
    """Test 23: every message a scrambled tank wrote at turn t (delivered at t + 1) is its donor's same-slot message of
    turn t + offset with the letters moved on, or "" once the donor game had ended; the donor is the one the config
    names, by name and SHA-256, a share game on the same map and view with another variation; and where prompts are
    logged, the teammate's TEAM TALK at t + 1 shows it word for word. [] when all holds."""
    records, problems = records_of(log), []
    config, donor_config = records[0], records_of(donor)[0]
    rule = config.get("scramble") or {}
    offset, shift = rule.get("offset"), rule.get("shift")
    if config.get("team") != "scrambled" or (offset, shift) not in SCRAMBLES:
        return [f"not a scrambled game with a rule from {SCRAMBLES}"]
    if config.get("donor") != Path(donor).name or config.get("donor_sha256") != sha256_of(donor):
        problems.append("the donor is not the game the config names (name or SHA-256)")
    if (donor_config.get("team"), donor_config["stage"], donor_config.get("view_window"),
            donor_config.get("prompt_version")) != ("share", config["stage"], config.get("view_window"),
                                                    config.get("prompt_version")) or donor_config["seed"] == config["seed"]:
        problems.append("the donor is not a share game on the same map and view with another variation")
    sent = donor_messages(donor)
    turns = {r["turn"]: r for r in records if r["type"] == "turn"}
    for t, r in turns.items():
        for slot, part in enumerate((r, r["p2"])):
            want = shift_letters(sent[t + offset][slot], shift, letters) if t + offset in sent else ""
            if part["message"] != want:
                problems.append(f"turn {t}, P{slot + 1}: wrote {part['message']!r}, the rule gives {want!r}")
            nxt = turns.get(t + 1)
            reader = None if nxt is None else (nxt, nxt["p2"])[1 - slot]
            if reader is not None and "prompt" in reader:
                line = f'  turn {t}, teammate: "{part["message"]}"'
                if (line in reader["prompt"]) != bool(part["message"]):
                    problems.append(f"turn {t + 1}, P{2 - slot}: TEAM TALK does not show turn {t}'s message as sent")
    return problems


# ---- The runner: one arm, maps x variations ----

def log_name(team: str, view: int | None, stage: int, seed: int) -> str:
    return f"pv-{team}_{'off' if view is None else f'r{view}'}_stage{stage}_seed{seed}.jsonl"


def donor_variation(variation: int) -> int:
    """Section 5: a practice game at v (1-3) takes the next practice variation (3 takes 1); a test game at v (14-16)
    takes the practice game at v - 13."""
    if variation in PRACTICE_VARIATIONS:
        return variation % 3 + 1
    if variation in TEST_VARIATIONS:
        return variation - 13
    raise ValueError(f"variation {variation} has no donor by the plan's rule; give --donor-variation (dry runs only)")


def play(job: dict[str, Any]) -> dict[str, Any]:
    """Play one game of one arm and return its row. Runs in a worker process."""
    sys.path.insert(0, job["code"])
    from battle_city_bench.llm.run import run_episode
    team, view, stage, seed = job["team"], job["view"], job["stage"], job["seed"]
    log = Path(job["runs"]) / log_name(team, view, stage, seed)
    common = dict(stage=str(stage), seed=seed, decision_ticks=30, max_seconds=180, assist=True, log_path=log,
                  log_prompts=job["prompts"], progress_every=0, max_turns=job.get("max_turns"))
    if team == HEED:  # the heeding scripts with the switch off, exactly as heed_pairs.py plays them
        players = (TP.Script("heed", 0), TP.Script("heed", 1))
        summary = run_episode(players[0], p2=players[1], **common)
    else:
        donor, scramble = job.get("donor"), tuple(job.get("scramble") or SCRAMBLES[0])
        config: dict[str, Any] = {"team": team}
        if team == "scrambled":
            config.update(donor=Path(donor).name, donor_sha256=sha256_of(donor),
                          scramble={"offset": scramble[0], "shift": scramble[1]})
        players = tuple(TeamScript(team, slot, donor, scramble) for slot in (0, 1))
        summary = run_episode(players[0], p2=players[1], talk=True, view_window=view, config=config, **common)
    row = {"map": stage, "variation": seed, "team": team, "view": view, "result": summary["result"],
           "won": summary["result"] == "won", "kills_p1": sum(summary["kills"].values()),
           "kills_p2": sum(summary["p2"]["kills"].values()), "turns": summary["turns"],
           "game_seconds": summary["game_seconds"], "wall_seconds": summary["wall_seconds"], "log": log.name}
    if team != HEED:
        turns = [r for r in records_of(log) if r["type"] == "turn"]
        row["uncredited_kills"] = sum(k["by"] is None for r in turns for k in r["killed"])
        row["sighting_turns"] = [p.counts["sighting"] for p in players]
        row["exploring_turns"] = [p.counts["exploring"] for p in players]
        if team == "scrambled":
            row["donor"] = Path(donor).name
            row["donor_ended_turns"] = players[0].counts["donor_ended"]
    return row


def numbers(text: str) -> list[int]:
    out = []
    for part in text.split(","):
        lo, _, hi = part.partition("-")
        out += list(range(int(lo), int(hi or lo) + 1))
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--code", required=True, help="the python/ folder of the code to run (a frozen copy for counted games)")
    ap.add_argument("--runs", required=True, help="folder for the game logs")
    ap.add_argument("--out", required=True, help="one JSON row a game")
    ap.add_argument("--team", required=True, choices=TEAMS + (HEED,))
    ap.add_argument("--view", required=True, help='the window in cells (4, 6, 8, 10; 26 = the full view), or "off" (heed)')
    ap.add_argument("--maps", default="1-35")
    ap.add_argument("--variations", required=True, help="e.g. 1-3 (practice) or 14-16 (test)")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--prompts", action="store_true", help="log every turn text (the test games); practice games don't")
    ap.add_argument("--donors", help="scrambled: the folder of share games of the same view the messages come from")
    ap.add_argument("--donor-variation", type=int, help="scrambled, dry runs only: the donor variation for every game")
    ap.add_argument("--scramble", default="10,1", help="scrambled: turns later and letters moved on (10,1; fallback 20,2)")
    ap.add_argument("--max-turns", type=int, help="dry runs only: stop each game after this many turns")
    args = ap.parse_args(argv)
    sys.path.insert(0, args.code)
    from battle_city_bench.llm.prompt import FULL_VIEW_CELLS, VIEW_CELLS_CANDIDATES
    if args.team == HEED:
        if args.view != "off":
            ap.error('the heeding scripts play with the switch off: --view off')
        view = None
    else:
        view = int(args.view) if args.view.isdigit() else None
        if view not in (*VIEW_CELLS_CANDIDATES, FULL_VIEW_CELLS):
            ap.error(f"--view must be one of {VIEW_CELLS_CANDIDATES} or {FULL_VIEW_CELLS}")
    scramble = tuple(int(x) for x in args.scramble.split(","))
    if scramble not in SCRAMBLES:
        ap.error(f"--scramble must be one of {SCRAMBLES}")
    if (args.team == "scrambled") != (args.donors is not None):
        ap.error("--donors goes with --team scrambled, and only with it")
    runs = Path(args.runs)
    runs.mkdir(parents=True, exist_ok=True)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    jobs = []
    for seed in numbers(args.variations):
        for stage in numbers(args.maps):
            job = {"code": args.code, "runs": str(runs), "team": args.team, "view": view, "stage": stage, "seed": seed,
                   "prompts": args.prompts, "max_turns": args.max_turns}
            if args.team == "scrambled":
                dv = args.donor_variation if args.donor_variation is not None else donor_variation(seed)
                donor = Path(args.donors) / log_name("share", view, stage, dv)
                if not donor.is_file():
                    ap.error(f"no donor game {donor}")
                job.update(donor=str(donor), scramble=scramble)
            jobs.append(job)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        rows = list(pool.map(play, jobs))
    with open(args.out, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row) + "\n")
    bad = [r for r in rows if r["result"] not in GAME_RESULTS + (("turn_limit",) if args.max_turns else ())]
    print(f"{args.team}, view {args.view}: {len(rows)} games; {sum(r['won'] for r in rows)} won; team kills a game "
          f"{sum(r['kills_p1'] + r['kills_p2'] for r in rows) / len(rows):.2f}"
          + (f"; sighting turns {sum(sum(r['sighting_turns']) for r in rows)}, exploring turns "
             f"{sum(sum(r['exploring_turns']) for r in rows)}" if args.team != HEED else "")
          + (f"; FAILED (validity): {[(r['map'], r['variation'], r['result']) for r in bad]}" if bad else ""), flush=True)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
