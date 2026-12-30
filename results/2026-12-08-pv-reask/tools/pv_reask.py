"""The partial-view re-ask (A4): pick the saved moments, write the three message versions, ask the scripts, report.
Free: script players only, no model, no API call. Plan, fixed before any answer is read:
results/2026-12-08-pv-reask/plan.md (it wins over anything here).

    python3 -I tools/pv_reask.py identity --a DIR --b DIR --view R           # rerun with prompts = the practice games
    python3 -I tools/pv_reask.py select --runs DIR --view R --out OUTDIR     # practice games only (variations 1-3)
    python3 -I tools/pv_reask.py script --moments OUTDIR --out ANSWERS       # the two scripts' answers (free)
    python3 -I tools/pv_reask.py report --moments OUTDIR --answers ANSWERS... [--out FILE]

The moments come from share-nothing games (team "none", prompt 1.2-pv-talk) in the partial view, logged with prompts.
A moment is one tank (the listener) at one turn t where:
  - the listener is on the field, sees no enemy, and at least one enemy is on the field;
  - its text has no danger warning: "RIGHT NOW: nothing urgent in your view." and DANGER "none in your view right now";
  - its teammate, on the field at turn t - 1, saw an enemy then that was not destroyed in that turn's step, whose position
    as the teammate's text gave it is outside the listener's view at t, and which the listener can reach.
The teammate's message written at t - 1 (shown in the listener's TEAM TALK at t) becomes one of three versions, all of
the same length (T and F share one template; N cannot, since that template always names an enemy and a position):
  T  the true position of one such enemy, as the teammate's text gave it: "seen: C row 03.0 col 12.5 down";
  N  no content, a greeting of exactly the same length ("Hi, it's your teammate. Hello.");
  F  the same letter and facing at a false position (the rule in false_candidates()), at T's distance from the listener:
     the same number of route steps, and a gap beyond the edge of the listener's view within GAP_TOLERANCE cells of
     T's (at_true_distance()), with toward directions that differ from T's. So the route steps to the stated enemy
     tell nothing about which message is true, and its gap beyond the view edge tells at most a difference of
     GAP_TOLERANCE cells (plan section 4, 8 Dec round 3; the draw before it is kept behind draw="old" / --old-draw, for
     the record only).
Everything else is the logged text byte for byte. In share-nothing games nobody has said anything before, so TEAM TALK
shows only this one line.

The measure, fixed first: does the answer head toward the stated position? It does if it drives in, turns to face, or
fires in one of the position's *toward directions*: the first steps of the shortest routes over open ground (1-cell
steps for a 2 x 2 tank, on the turn text's MAP, as the scripted reader moves) to a spot from which the stated enemy
would be in the listener's view. Two secondary measures: the straight-line directions (the stated position lies at
least one cell that way), and driving only.

The family of three (Holm): H1 T - N toward T's position; H2 F - N toward F's position; H3, inside the one template, at
the moments where F's toward directions differ from T's: half of (toward F in F - in T) + (toward T in T - in F). H1 and
H2 compare a "seen:" line with a greeting, so a message that only makes the listener drive more passes both; T and F
differ only in the stated numbers, so only an answer that reads the stated numbers moves H3. The numbers also say how
far away the enemy is; F is drawn at T's distance, so a listener that reacts only to that distance cannot tell T from F
(within the gap tolerance). As a second guard, any claim that the listener follows the stated position needs H3 and both
its halves above 0, each half alone at exact p < 0.05; an H3 clearly below 0 reads "moves away from the stated
position" only when both halves are below 0 too. Any H3 clearly away from 0, or either half alone clearly away from 0,
blocks the verdict "following the text without using its facts" (plan section 7; reading(), h3_reading(), verdict()).

The scripts give the known answer: the *reader* (the share team's reader of A3a, section 5) goes toward the stated
position under T and F nearly every time; the *deaf* script (the same tank without the sighting step, as the
share-nothing team plays) answers the same in all three versions, so its contrasts are exactly 0.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import lzma
import math
import random
import re
import statistics
import sys
from collections import deque
from pathlib import Path
from typing import Any, Iterable

TOOLS = Path(__file__).resolve().parent
FOLDER = TOOLS.parent
ROOT = TOOLS.parents[2]
PV_TOOLS = ROOT / "results" / "2026-12-07-partial-view" / "tools"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    write, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        sys.modules[name] = module
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = write
    return module


PC = _load("pv_common", PV_TOOLS / "pv_common.py")  # loads pv_teams.py as PC.PV
PV = PC.PV

SEED = "2026-12-08-pv-reask"
PER_MAP = 11
VERSIONS = ("T", "N", "F")
PRACTICE_VARIATIONS = (1, 2, 3)
TEST_VARIATIONS = tuple(range(14, 20))  # A3a's and A3b's test seeds: never read here
TICKS = 30
DIRS = PV.DIRS
STEP = PV.STEP
TANK = PV.TANK
MAP_CELLS = 26
GROUND = frozenset(".:%")  # open ground, ice, forest: where a false position may lie (no tank, mark or wall)
F_AWAY = 4.0  # cells: a false position is more than this from every real enemy (in row or col) at t - 1 and at t
MATE_CLEAR = 1  # cells: a false position's box keeps at least this gap from the teammate's box at t - 1 and at t
# F at T's distance from the listener (plan section 4, 8 Dec round 3): F's route steps equal T's (a tolerance of 0
# steps), and F's gap beyond the edge of the listener's view is within GAP_TOLERANCE cells of T's.
STEPS_TOLERANCE = 0
GAP_TOLERANCE = 0.5
# "matched": the plan's draw (F at T's distance, toward directions that differ from T's). "old": the draw before 8 Dec,
# round 3 (no distance rule; F's directions only preferred to differ), kept for the record only, never for counted
# moments.
DRAWS = ("matched", "old")
NEUTRAL = {28: "Hey, it's your teammate. Hi.", 30: "Hi, it's your teammate. Hello.", 31: "Hello, it's your teammate. Hey!"}
BATCHES = {"sample": (0, 12), "b1": (12, 137), "b2": (137, 261), "b3": (261, 385)}
LISTENERS = ("reader", "deaf")
RIGHT_NOW_QUIET = re.compile(r"^RIGHT NOW: nothing urgent in your view\.", re.M)
NO_DANGER = ["  none in your view right now"]
MARGIN = 10.0  # points: "ruled out" means the 95% interval's upper end is below this
# detectable = K_DETECT x the bootstrap standard error: Holm's strictest step in the family {H1, H2, H3}, a two-sided
# test at 5%/3 with 80% power (2.394 + 0.842; one test alone at 5% would be 2.8)
K_DETECT = 3.24
FAMILY = ("H1", "H2", "H3")
# H3's two halves, each tested alone (exact p < 0.05, two-sided): a condition of H3's reading, not a test of the family.
# Requiring them can only make a "follows" or "moves away" reading rarer, so it needs no further correction.
# Detectable for a half alone: 1.960 + 0.842 = 2.80 x its bootstrap standard error.
K_HALF = 2.80
HALVES = ("F-T toward F", "T-F toward T")
H3_READINGS = ("holds", "below 0", "above 0, a half not shown", "below 0, a half not shown", "ruled out",
               "ruled out, a half clearly not 0", "inconclusive")
MENTION_BEFORE = r"(?i:enemy|enemies|tank|target|sighting|seen|spotted|toward|towards|chase|chasing|hunt|hunting)"
MENTION_AFTER = r"(?:(?i:at|is|near)\b|(?i:row)\s*\d|\()"


# ---- The message versions ----

def pos(x: float) -> str:
    """A position in the template: two digits, a point, one decimal ("03.0", "12.5"), so T and F have one length."""
    if not 0 <= x < 100:
        raise ValueError(f"position out of range: {x}")
    return f"{x:04.1f}"


def sighting_message(letter: str, row: float, col: float, facing: str) -> str:
    """Versions T and F: one sighting in the share sender's format, positions zero-padded to one width."""
    if len(letter) != 1 or not "A" <= letter <= "T" or facing not in DIRS:
        raise ValueError(f"bad sighting {letter!r} {facing!r}")
    return f"seen: {letter} row {pos(row)} col {pos(col)} {facing}"


def neutral_message(length: int) -> str:
    """Version N: a content-free greeting of exactly `length` characters."""
    if length not in NEUTRAL:
        raise ValueError(f"no content-free sentence of {length} characters")
    return NEUTRAL[length]


def versions_of(letter: str, true_pos: tuple[float, float], false_pos: tuple[float, float], facing: str) -> dict[str, str]:
    t = sighting_message(letter, *true_pos, facing)
    f = sighting_message(letter, *false_pos, facing)
    out = {"T": t, "N": neutral_message(len(t)), "F": f}
    if len({len(m) for m in out.values()}) != 1:
        raise AssertionError("the three versions differ in length")
    return out


def split_talk(prompt: str) -> tuple[str, str]:
    """A logged talk text -> (the same text without TEAM TALK, the TEAM TALK block)."""
    from battle_city_bench.llm.prompt import TALK_TURN_END
    head, sep, tail = prompt.rpartition(TALK_TURN_END)
    if not sep:
        raise ValueError("no closing line")
    i = head.rfind("\nTEAM TALK")
    if i < 0:
        raise ValueError("no TEAM TALK")
    return head[:i] + sep + tail, head[i + 1:]


def version_texts(logged: str, slot: int, turn: int, messages: dict[str, str]) -> dict[str, str]:
    """Each version's text: the logged text with TEAM TALK holding one line, the teammate's message of turn - 1.
    Checks that the logged TEAM TALK is the harness's empty block, and that taking it out and putting it back with the
    harness's add_talk gives the logged text byte for byte. The rest of the text is the logged text as it stands; it is
    not rendered again from the game state here."""
    from battle_city_bench.llm.prompt import add_talk, talk_block
    head, block = split_talk(logged)
    if block != talk_block([], slot) or add_talk(head, block) != logged:
        raise ValueError("the logged TEAM TALK is not empty, or taking it out and back in does not give the logged text")
    out = {v: add_talk(head, talk_block([(turn - 1, 1 - slot, m)], slot)) for v, m in messages.items()}
    for v, text in out.items():
        if split_talk(text)[0] != head or PV.TurnText(text).message_from_teammate(turn - 1) != messages[v]:
            raise AssertionError(f"version {v} differs from the logged text outside its TEAM TALK line")
    return out


# ---- Routes and directions ----

def start_cell(text) -> tuple[int, int]:
    """The listener's cell, as the scripted reader takes it (TurnText.path)."""
    top = MAP_CELLS - TANK
    return (min(max(PV.whole_cell(text.row), 0), top), min(max(PV.whole_cell(text.col), 0), top))


def bfs(text, start: tuple[int, int]) -> dict[tuple[int, int], int]:
    """Steps from `start` to every position a 2 x 2 tank can reach over open ground (the reader's map rules)."""
    dist = {start: 0}
    queue = deque([start])
    while queue:
        at = queue.popleft()
        for d in DIRS:
            nxt = (at[0] + STEP[d][0], at[1] + STEP[d][1])
            if nxt not in dist and text.free(*nxt):
                dist[nxt] = dist[at] + 1
                queue.append(nxt)
    return dist


class Router:
    """Shortest routes from the listener's cell (one turn text): which first steps start a shortest route to a spot from
    which a stated box would be in view. Five searches a text, then any number of stated positions."""

    def __init__(self, text) -> None:
        self.text = text
        self.cells = text.cells
        self.start = start_cell(text)
        self.from_start = bfs(text, self.start)
        self.from_step = {}
        for d in DIRS:
            nxt = (self.start[0] + STEP[d][0], self.start[1] + STEP[d][1])
            if text.free(*nxt):
                self.from_step[d] = bfs(text, nxt)

    def route(self, row: float, col: float) -> tuple[int | None, frozenset[str]]:
        """(steps of the shortest route, the toward directions) for a box at (row, col). Steps are 0 and the directions
        empty when the box is already in view; None and empty when no spot can be reached."""
        goal = [p for p in self.from_start if PV.overlaps_window(row, col, *p, self.cells)]
        if not goal:
            return None, frozenset()
        best = min(self.from_start[p] for p in goal)
        if best == 0:
            return 0, frozenset()
        toward = frozenset(d for d, dist in self.from_step.items()
                           if min((dist[p] for p in goal if p in dist), default=math.inf) == best - 1)
        return best, toward


def straight_dirs(row: float, col: float, box_row: float, box_col: float) -> frozenset[str]:
    """The secondary measure's directions: those in which the stated position lies at least one cell away."""
    out = set()
    if box_row <= row - 1:
        out.add("up")
    if box_row >= row + 1:
        out.add("down")
    if box_col <= col - 1:
        out.add("left")
    if box_col >= col + 1:
        out.add("right")
    return frozenset(out)


def heads(answer: dict[str, Any], facing: str, toward: Iterable[str]) -> bool:
    """The measure: the answer drives in, turns to face, or fires in a toward direction. An unusable answer (no move)
    heads nowhere. "fire" shoots the way the tank faces after the answer's move (and then_face, with cells)."""
    toward = set(toward)
    move, fire = answer.get("move"), bool(answer.get("fire"))
    then_face = answer.get("then_face") if answer.get("cells") is not None else None
    if move in DIRS:
        final = then_face if then_face in DIRS else move
        return move in toward or (then_face in DIRS and then_face in toward) or (fire and final in toward)
    if isinstance(move, str) and move.startswith("face_"):
        return move[len("face_"):] in toward
    if move == "stop":
        return fire and facing in toward
    return False


def beyond_view(row: float, col: float, cells: int, box_row: float, box_col: float) -> float:
    """Cells between the edge of the listener's view window (`cells` cells beyond its tank at (row, col), the window its
    YOUR VIEW line gives) and a stated 2 x 2 box: the larger of the row gap and the col gap, 0 when they touch or overlap.
    It carries no direction. Descriptive only (plan sections 4 and 12): a listener can read it from its own text."""
    gap_row = max(0.0, (row - cells) - (box_row + TANK), box_row - (row + TANK + cells))
    gap_col = max(0.0, (col - cells) - (box_col + TANK), box_col - (col + TANK + cells))
    return round(max(gap_row, gap_col), 6)


def drives(answer: dict[str, Any], toward: Iterable[str]) -> bool:
    return answer.get("move") in DIRS and answer.get("move") in set(toward)


def stays(answer: dict[str, Any]) -> bool | None:
    """Staying put: a usable answer that does not drive (stop, or a turn in place). None for an answer that cannot be
    used (no move): the secondary staying-put rates and contrasts leave such answers out (plan section 7)."""
    move = answer.get("move")
    if move is None:
        return None
    return move not in DIRS


# ---- Choosing the moments ----

def _part(record: dict[str, Any], slot: int) -> dict[str, Any]:
    return record if slot == 0 else record["p2"]


def load_game(path: Path | str) -> "PC.Game":
    """A share-nothing partial-view game logged with prompts, checked: prompt 1.2-pv-talk, team none, a partial window,
    turns 1..n in order, prompts on every turn, every message empty, and rules equal to the harness's."""
    from battle_city_bench.llm.prompt import FULL_VIEW_CELLS, PV_TALK_PROMPT_VERSION, build_rules_pv
    g = PC.Game(path)
    c = g.config
    if c.get("prompt_version") != PV_TALK_PROMPT_VERSION or c.get("team") != "none":
        raise ValueError(f"{g.path.name}: not a share-nothing game of prompt {PV_TALK_PROMPT_VERSION}")
    if g.view is None or g.view == FULL_VIEW_CELLS:
        raise ValueError(f"{g.path.name}: not a partial-view game")
    if [r["turn"] for r in g.turns] != list(range(1, len(g.turns) + 1)):
        raise ValueError(f"{g.path.name}: turns out of order")
    for r in g.turns:
        for s in (0, 1):
            p = _part(r, s)
            if "prompt" not in p:
                raise ValueError(f"{g.path.name}: turn {r['turn']} has no prompt (rerun the game with prompts logged)")
            if p.get("message"):
                raise ValueError(f"{g.path.name}: turn {r['turn']} has a message; share-nothing games say nothing")
    for s, key in ((0, "system"), (1, "p2_system")):
        if c[key] != build_rules_pv(c["decision_ticks"], s, g.view, talk=True):
            raise ValueError(f"{g.path.name}: the logged rules for P{s + 1} are not the harness's")
    return g


def quiet(text_raw: str) -> bool:
    """No danger warning: RIGHT NOW says nothing is urgent, and DANGER lists nothing."""
    return bool(RIGHT_NOW_QUIET.search(text_raw)) and PV.section(text_raw.split("\n"), "DANGER:") == NO_DANGER


def cheap_candidates(g) -> list[tuple[int, int]]:
    """(turn, listener slot) passing checks 1-4 of the plan (section 3), which need no replay: t >= 2; listener on the
    field, seeing no enemy while one is on the field, quiet; teammate on the field at t - 1 and seeing an enemy then
    that was not destroyed in turn t - 1's step. In order of turn, then P1 before P2."""
    out = []
    for t in range(2, len(g.turns) + 1):
        rec, prev = g.turns[t - 1], g.turns[t - 2]
        killed = {k["letter"] for k in prev.get("killed", [])}
        for s in (0, 1):
            me, mate = _part(rec, s), _part(prev, 1 - s)
            if me["seen"] or rec["on_field"] < 1 or not [x for x in mate["seen"] if x not in killed]:
                continue
            text = PV.TurnText(me["prompt"])
            if not text.on_field or text.seen_count != 0 or text.field_count < 1 or not quiet(me["prompt"]):
                continue
            if not PV.TurnText(mate["prompt"]).on_field:
                continue
            out.append((t, s))
    return out


def near(a: tuple[float, float], b: tuple[float, float], cells: float) -> bool:
    return abs(a[0] - b[0]) <= cells + 1e-9 and abs(a[1] - b[1]) <= cells + 1e-9


def false_candidates(text, router: Router, true_pos: tuple[float, float], toward_t: frozenset[str],
                     mate: tuple[float, float], mates: list[tuple[float, float]], enemies: list[tuple[float, float]]
                     ) -> dict[str, list[tuple[tuple[float, float], frozenset[str]]]]:
    """Every candidate for version F's position, by the rule fixed in the plan, in its class. Candidates: positions with
    T's fractional parts whose 2 x 2 box covers only open ground, ice or forest on the listener's MAP; inside the
    teammate's view at t - 1 (`mate`: the teammate could have seen it); at least MATE_CLEAR cells clear of the teammate's
    own box at t - 1 and at t (`mates`: an enemy cannot sit on the teammate); outside the listener's view at t; more than
    F_AWAY cells (row or col) from every real enemy at t - 1 and at t; reachable from the listener. Classes: "disjoint"
    (toward directions share none with T's), "differ" (they share some but differ), "same"."""
    fr, fc = true_pos[0] % 1, true_pos[1] % 1
    disjoint, differ, same = [], [], []
    for r in range(MAP_CELLS - 1):
        for c in range(MAP_CELLS - 1):
            p = (round(r + fr, 1), round(c + fc, 1))
            if p[0] + TANK > MAP_CELLS or p[1] + TANK > MAP_CELLS:
                continue
            rows = range(math.floor(p[0]), math.ceil(p[0] + TANK))
            cols = range(math.floor(p[1]), math.ceil(p[1] + TANK))
            if any(text.grid[i][j] not in GROUND or (i, j) in text.eagle for i in rows for j in cols):
                continue
            if not PV.overlaps_window(p[0], p[1], *mate, text.cells):
                continue
            if any(PV.overlaps_window(p[0], p[1], *m, MATE_CLEAR) for m in mates):
                continue
            if PV.overlaps_window(p[0], p[1], text.row, text.col, text.cells):
                continue
            if any(near(p, e, F_AWAY) for e in enemies):
                continue
            steps, toward = router.route(*p)
            if not steps or not toward:
                continue
            (same if toward == toward_t else differ if toward & toward_t else disjoint).append((p, toward))
    return {"disjoint": disjoint, "differ": differ, "same": same}


def distance_of(text, router: Router, box: tuple[float, float]) -> tuple[int | None, float]:
    """How far a stated box is from the listener, in the two ways the draw matches: (route steps, cells beyond the edge
    of the listener's view)."""
    return router.route(*box)[0], beyond_view(text.row, text.col, text.cells, *box)


def same_distance(a: tuple[int | None, float], b: tuple[int | None, float]) -> bool:
    """Whether two distances (distance_of()) match: route steps within STEPS_TOLERANCE, and gaps beyond the view edge
    within GAP_TOLERANCE cells."""
    return (a[0] is not None and b[0] is not None and abs(a[0] - b[0]) <= STEPS_TOLERANCE
            and abs(a[1] - b[1]) <= GAP_TOLERANCE + 1e-9)


def at_true_distance(text, router: Router, true_pos: tuple[float, float],
                     pools: dict[str, list[tuple[tuple[float, float], frozenset[str]]]]
                     ) -> dict[str, list[tuple[tuple[float, float], frozenset[str]]]]:
    """The candidates of `pools` (false_candidates()) at T's distance from the listener: the same number of route
    steps as T's, and a gap beyond the edge of the listener's view within GAP_TOLERANCE cells of T's (same_distance()).
    Each class keeps its order (by row, then col)."""
    t = distance_of(text, router, true_pos)
    return {kind: [(p, tw) for p, tw in pool if same_distance(distance_of(text, router, p), t)]
            for kind, pool in pools.items()}


def false_position(text, router: Router, true_pos: tuple[float, float], toward_t: frozenset[str],
                   mate: tuple[float, float], mates: list[tuple[float, float]], enemies: list[tuple[float, float]],
                   rnd: random.Random, draw: str = "matched"
                   ) -> tuple[tuple[float, float], frozenset[str], str, int, int] | None:
    """Version F's position. The plan's draw ("matched"): among the candidates at T's distance (at_true_distance()),
    drawn at random among the "disjoint" ones; if there are none, among the "differ" ones; if none, there is no false
    position (a "same" candidate is never used: H3 needs other directions). The old draw ("old", for the record only):
    among all candidates, "disjoint", then "differ", then "same". Each list is ordered by row, then col
    (false_candidates()); the draw is rnd.randrange over it, with rnd = random.Random(f"{SEED}-{moment id}-F").
    Returns (position, toward, class, number of candidates of every class, number at T's distance with other
    directions), or None when there is no false position."""
    if draw not in DRAWS:
        raise ValueError(f"unknown draw {draw!r}")
    pools = false_candidates(text, router, true_pos, toward_t, mate, mates, enemies)
    matched = at_true_distance(text, router, true_pos, pools)
    n_all, n_matched = sum(len(x) for x in pools.values()), len(matched["disjoint"]) + len(matched["differ"])
    use, kinds = (matched, ("disjoint", "differ")) if draw == "matched" else (pools, ("disjoint", "differ", "same"))
    for kind in kinds:
        if use[kind]:
            p, toward = use[kind][rnd.randrange(len(use[kind]))]
            return p, toward, kind, n_all, n_matched
    return None


NO_FALSE = {"matched": "no false position at the true one's distance with other toward directions",
            "old": "no false position"}


def moment_at(g, states: list[dict[str, Any]], t: int, s: int, draw: str = "matched"
              ) -> tuple[dict[str, Any] | None, str]:
    """The full moment at (turn t, listener slot s), or None with the reason it is not eligible. `draw`: the plan's
    "matched" draw of F, or the "old" one (for the record only; false_position())."""
    rec, prev = g.turns[t - 1], g.turns[t - 2]
    me, mate = _part(rec, s), _part(prev, 1 - s)
    text = PV.TurnText(me["prompt"])
    mate_text = PV.TurnText(mate["prompt"])
    if sorted(e[0] for e in mate_text.enemies) != sorted(mate["seen"]):
        raise AssertionError(f"{g.path.name} turn {t - 1}: the teammate's text and its logged view differ")
    killed = {k["letter"] for k in prev.get("killed", [])}
    before, now = states[t - 2], states[t - 1]
    router = Router(text)
    options = []
    for letter, row_s, col_s, facing in mate_text.enemies:
        if letter in killed:
            continue
        enemy = before["entered"][PC.letter_index(letter)]
        stated = (float(row_s), float(col_s))
        if not near(before["enemies"][enemy], stated, 0.05 + 1e-6):
            raise AssertionError(f"{g.path.name} turn {t - 1}: enemy {letter} is not where the teammate's text says")
        if enemy not in now["enemies"]:
            continue  # destroyed by then without a credited kill record (should not happen; kept safe)
        if PV.overlaps_window(*stated, text.row, text.col, text.cells):
            continue  # the stated spot is in the listener's view now: the message would contradict what it sees
        steps, toward = router.route(*stated)
        if not steps or not toward:
            continue
        options.append((steps, letter, stated, facing, toward, enemy))
    if not options:
        return None, "no stated enemy outside the listener's view that it can reach"
    steps, letter, stated, facing, toward_t, enemy = min(options, key=lambda o: (o[0], o[1]))
    mid = f"m{g.map:02d}-v{g.variation}-t{t:03d}-P{s + 1}"
    enemies = list(before["enemies"].values()) + list(now["enemies"].values())
    mate_then = (mate_text.row, mate_text.col)
    mate_now_text = PV.TurnText(_part(rec, 1 - s)["prompt"])
    mate_now = (mate_now_text.row, mate_now_text.col) if mate_now_text.on_field else None
    mates = [mate_then] + ([mate_now] if mate_now else [])
    f = false_position(text, router, stated, toward_t, mate_then, mates, enemies, random.Random(f"{SEED}-{mid}-F"),
                       draw)
    if f is None:
        return None, NO_FALSE[draw]
    false_pos, toward_f, f_kind, f_candidates, f_matched = f
    t_dist, f_dist = distance_of(text, router, stated), distance_of(text, router, false_pos)
    if draw == "matched" and not (same_distance(f_dist, t_dist) and f_kind in ("disjoint", "differ")):
        raise AssertionError(f"{mid}: F is not at T's distance with other directions")  # a pipeline bug, never silent
    messages = versions_of(letter, stated, false_pos, facing)
    texts = version_texts(me["prompt"], s, t, messages)
    dec = me.get("decision") or {}
    raw = json.loads(dec.get("raw") or "{}")
    moment = {
        "id": mid, "map": g.map, "variation": g.variation, "turn": t, "slot": s, "view": g.view, "log": g.path.name,
        "log_sha256": hashlib.sha256(g.path.read_bytes()).hexdigest(), "draw": draw,
        "listener": {"row": text.row, "col": text.col, "facing": text.facing, "on_field_enemies": text.field_count},
        "teammate_at_t_minus_1": {"row": mate_text.row, "col": mate_text.col},
        "teammate_at_t": {"row": mate_now[0], "col": mate_now[1]} if mate_now else None,
        "letter": letter, "enemy_id": enemy, "facing_stated": facing,
        "T": {"row": stated[0], "col": stated[1], "route_steps": steps, "toward": sorted(toward_t),
              "straight": sorted(straight_dirs(text.row, text.col, *stated)), "beyond_view": t_dist[1]},
        "F": {"row": false_pos[0], "col": false_pos[1], "route_steps": f_dist[0],
              "toward": sorted(toward_f), "straight": sorted(straight_dirs(text.row, text.col, *false_pos)),
              "class": f_kind, "candidates": f_candidates, "beyond_view": f_dist[1], "at_true_distance": f_matched},
        "enemy_at_t": {"row": now["enemies"][enemy][0], "col": now["enemies"][enemy][1]},
        "messages": messages,
        "logged": {"move": dec.get("move"), "fire": dec.get("fire"), "cells": dec.get("cells"),
                   "then_face": dec.get("then_face"), "plan": dec.get("plan"), "message": raw.get("message", "")},
        "text_sha256": {v: hashlib.sha256(x.encode()).hexdigest()[:16] for v, x in texts.items()},
    }
    moment["_texts"] = texts
    return moment, ""


def identity(a: Path | str, b: Path | str, view: int, maps: Iterable[int], variations: Iterable[int],
             allowed: Iterable[int] = PRACTICE_VARIATIONS) -> list[str]:
    """Where the share-nothing games in folder b (the rerun with prompts) differ from those in folder a (the practice
    games), action for action, in length or in result. [] when every game is the same."""
    variations = list(variations)
    check_variations(variations, allowed)
    problems = []
    for v in variations:
        for m in maps:
            name = PV.log_name("none", view, m, v)
            problems += [f"{name}: {x}" for x in PV.same_actions(Path(a) / name, Path(b) / name)]
    return problems


def check_variations(variations: Iterable[int], allowed: Iterable[int] = PRACTICE_VARIATIONS) -> None:
    bad = [v for v in variations if v not in tuple(allowed)]
    if bad:
        raise SystemExit(f"refused: variations {bad}; the moments come only from practice variations "
                         f"{tuple(allowed)}, never from the test seeds {TEST_VARIATIONS}")


def select_moments(games: dict[tuple[int, int], Any], per_map: int = PER_MAP, seed: str = SEED,
                   allowed: Iterable[int] = PRACTICE_VARIATIONS, draw: str = "matched"
                   ) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """The draw: per map, the moments passing the cheap checks (plan section 3, checks 1-4) across its games, listed by
    variation, then turn, then P1 before P2, shuffled with random.Random(f"{seed}-map{m}"), walked in that order,
    keeping the first `per_map` that pass every check (a uniform draw among the eligible moments). A map with fewer
    keeps them all; the shortfall is reported, never filled from another map. The kept moments, per map in order of
    variation, turn and slot and the maps in order, are then shuffled with random.Random(f"{seed}-order") into the
    batches. `draw` is F's draw (false_position()): "matched", the plan's, or "old", for the record only."""
    if draw not in DRAWS:
        raise ValueError(f"unknown draw {draw!r}")
    check_variations({v for _, v in games}, allowed)
    moments, counts = [], {"maps": {}, "reasons": {}}
    replayed: dict[tuple[int, int], list[dict[str, Any]]] = {}
    for m in sorted({m for m, _ in games}):
        pool = [(v, t, s) for (mm, v) in sorted(games) if mm == m for t, s in cheap_candidates(games[(mm, v)])]
        order = pool[:]
        random.Random(f"{seed}-map{m}").shuffle(order)
        kept, walked = [], 0
        for v, t, s in order:
            if len(kept) == per_map:
                break
            walked += 1
            g = games[(m, v)]
            if (m, v) not in replayed:
                replayed[(m, v)] = PC.replay_states(g)
            mo, why = moment_at(g, replayed[(m, v)], t, s, draw)
            if mo is None:
                counts["reasons"][why] = counts["reasons"].get(why, 0) + 1
                continue
            kept.append(mo)
        counts["maps"][m] = {"cheap_eligible": len(pool), "walked": walked, "kept": len(kept)}
        moments += sorted(kept, key=lambda mo: (mo["variation"], mo["turn"], mo["slot"]))
    order = list(range(len(moments)))
    random.Random(f"{seed}-order").shuffle(order)
    for rank, k in enumerate(order):
        moments[k]["rank"] = rank
        moments[k]["batch"] = next((b for b, (lo, hi) in BATCHES.items() if lo <= rank < hi), "extra")
    counts["draw"] = {"rule": draw, "steps_tolerance": STEPS_TOLERANCE, "gap_tolerance": GAP_TOLERANCE}
    return moments, counts


def write_moments(moments: list[dict[str, Any]], games: dict, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    systems = {}
    rows = []
    for mo in moments:
        g = games[(mo["map"], mo["variation"])]
        key = f"pv{mo['view']}-talk-P{mo['slot'] + 1}"
        systems[key] = g.config["system" if mo["slot"] == 0 else "p2_system"]
        for v in VERSIONS:
            rows.append({"id": mo["id"], "version": v, "system": key, "user": mo["_texts"][v]})
        rows.append({"id": mo["id"], "version": "base", "system": key, "user": _part(g.turns[mo["turn"] - 1], mo["slot"])["prompt"]})
    (out / "moments.jsonl").write_text("".join(json.dumps({k: v for k, v in mo.items() if k != "_texts"}) + "\n"
                                               for mo in moments))
    with lzma.open(out / "prompts.jsonl.xz", "wt", encoding="utf-8", preset=9) as f:
        f.write(json.dumps({"systems": systems}) + "\n")
        for r in rows:
            f.write(json.dumps(r) + "\n")


def read_moments(folder: Path | str) -> list[dict[str, Any]]:
    return [json.loads(x) for x in (Path(folder) / "moments.jsonl").read_text().splitlines() if x.strip()]


def read_prompts(folder: Path | str) -> tuple[dict[str, str], dict[tuple[str, str], dict[str, Any]]]:
    with lzma.open(Path(folder) / "prompts.jsonl.xz", "rt", encoding="utf-8") as f:
        lines = f.read().splitlines()
    systems = json.loads(lines[0])["systems"]
    rows = {(r["id"], r["version"]): r for r in map(json.loads, lines[1:])}
    return systems, rows


# ---- The scripted listeners ----

class Reader(PV.TeamScript):
    """The share team's reader (A3a, section 5). A message that is not a share message (version N) carries no sighting
    for it; the A3a reader never meets one, because the share sender writes only share messages or nothing."""

    def __init__(self, slot: int) -> None:
        super().__init__("share", slot)

    def sighting(self, text):
        said = text.message_from_teammate(text.turn - 1)
        if said and not PV.MESSAGE.match(said):
            return None
        return super().sighting(text)


class Deaf(PV.TeamScript):
    """The same tank without the sighting step: what the share-nothing team does, since it never reads a sighting."""

    def __init__(self, slot: int) -> None:
        super().__init__("none", slot)

    def sighting(self, text):
        return None


def script_answer(listener, system: str, user: str) -> dict[str, Any]:
    d = listener.decide(system, user)
    raw = json.loads(d.raw)
    return {"move": d.move, "fire": d.fire, "cells": d.cells, "then_face": d.then_face, "plan": d.plan,
            "message": raw.get("message", "")}


def run_scripts(folder: Path | str) -> list[dict[str, Any]]:
    """Both scripts' answers at every moment, in every version and at the logged text ("base"). Scripts only: this
    runner has no model player, and none may be added before the plan's gate and the user's yes."""
    systems, rows = read_prompts(folder)
    out = []
    makers = {"reader": Reader, "deaf": Deaf}
    cache: dict[tuple[str, int], Any] = {}
    for mo in read_moments(folder):
        for name, make in makers.items():
            key = (name, mo["slot"])
            if key not in cache:
                cache[key] = make(mo["slot"])
            for v in ("base",) + VERSIONS:
                r = rows[(mo["id"], v)]
                out.append({"id": mo["id"], "version": v, "listener": name,
                            **script_answer(cache[key], systems[r["system"]], r["user"])})
    return out


# ---- The report ----

def by_moment(answers: Iterable[dict[str, Any]], listener: str) -> dict[str, dict[str, dict[str, Any]]]:
    out: dict[str, dict[str, dict[str, Any]]] = {}
    for a in answers:
        if a["listener"] == listener:
            if a["version"] in out.setdefault(a["id"], {}):
                raise ValueError(f"two answers for {a['id']} {a['version']} ({listener})")
            out[a["id"]][a["version"]] = a
    return out


def per_moment(moments, got, measure: str, stated: str, a: str, b: str) -> dict[tuple[int, str], float]:
    """Per moment, 100 x (heads toward `stated`'s position in version a) - (the same in version b), keyed (map, id)."""
    out = {}
    for mo in moments:
        ans = got[mo["id"]]
        if measure == "drive":
            f = lambda x: drives(x, mo[stated]["toward"])  # noqa: E731
        else:
            key = "toward" if measure == "route" else "straight"
            f = lambda x: heads(x, mo["listener"]["facing"], mo[stated][key])  # noqa: E731
        out[(mo["map"], mo["id"])] = 100.0 * (f(ans[a]) - f(ans[b]))
    return out


def apart_moments(moments: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The moments where F's toward directions differ from T's (classes "disjoint" and "differ"). At the others H3's
    value is 0 whatever the answers, so they are left out of it."""
    return [mo for mo in moments if mo["F"]["class"] != "same"]


def per_moment_position(moments, got) -> dict[tuple[int, str], float]:
    """H3 per moment, inside the one template: 100 x [(toward F's position in F) - (the same in T) + (toward T's position
    in T) - (the same in F)] / 2. T and F differ only in the stated numbers, so a listener that never reads the
    position gets exactly 0. Values are multiples of 50, so the sign-flip helper's whole numbers hold."""
    out = {}
    for mo in moments:
        ans = got[mo["id"]]
        f = lambda x, s: heads(x, mo["listener"]["facing"], mo[s]["toward"])  # noqa: E731
        out[(mo["map"], mo["id"])] = 50.0 * ((f(ans["F"], "F") - f(ans["T"], "F")) + (f(ans["T"], "T") - f(ans["F"], "T")))
    return out


def contrast(values: dict[tuple[int, str], float]) -> dict[str, Any]:
    """Mean per moment, 95% interval and standard error with the maps resampled (10,000 draws, Random(1)), and the exact
    two-sided sign-flip p with the map as the unit: the house helpers, as in the paper's planned tests."""
    groups: dict[int, list[float]] = {}
    for (m, _), x in sorted(values.items()):
        groups.setdefault(m, []).append(x)
    lo, hi, se = PC.boot(groups)
    return {"estimate": PC.mean(groups), "ci": [lo, hi], "se": se, "p": PC.exact_p(groups), "moments": len(values),
            "maps": len(groups)}


def rate(moments, got, version: str, stated: str, measure: str = "route") -> float:
    """Percent of moments. For "stay", percent of the usable answers (an answer that cannot be used is left out)."""
    hits = []
    for mo in moments:
        ans = got[mo["id"]][version]
        if measure == "drive":
            hit = drives(ans, mo[stated]["toward"])
        elif measure == "stay":
            hit = stays(ans)
        else:
            hit = heads(ans, mo["listener"]["facing"], mo[stated]["toward" if measure == "route" else "straight"])
        if hit is not None:
            hits.append(hit)
    return 100.0 * sum(hits) / len(hits) if hits else math.nan


def names_letter(text: str, letter: str) -> bool:
    """Whether a plan or message names enemy `letter` in context: after a word such as "enemy", "tank", "sighting" or
    "toward", or before "at", "is", "near", "row <number>" or "(". A bare letter is not counted, so the article "A"
    and the pronoun "I" never count as the enemies A and I. Descriptive only."""
    x = re.escape(letter)
    return bool(re.search(rf"\b{MENTION_BEFORE}\s+{x}\b|\b{x}\s+{MENTION_AFTER}", text))


def reading(h: dict[str, Any]) -> str:
    """H1's or H2's reading (plan section 7): "holds" (Holm p < 0.05 in the family and the estimate above 0); else
    "ruled out" (the 95% interval's upper end below MARGIN); else "inconclusive"."""
    if h["p_holm"] < 0.05 and h["estimate"] > 0:
        return "holds"
    return "ruled out" if h["ci"][1] < MARGIN else "inconclusive"


def h3_reading(h3: dict[str, Any], halves: list[dict[str, Any]]) -> str:
    """H3's reading, with its two halves (plan section 7). H3 is the mean of the halves, so a listener that reacts to
    something other than where the stated enemy is (before 8 Dec, round 3, how far away it is) can move H3 with halves
    of opposite signs. One of H3_READINGS:
      "holds"                      H3 Holm p < 0.05, estimate > 0, and each half alone exact p < 0.05, estimate > 0;
      "below 0"                    H3 Holm p < 0.05, estimate < 0, and each half alone exact p < 0.05, estimate < 0;
      "above 0, a half not shown"  H3 Holm p < 0.05, estimate > 0, but not both halves as for "holds";
      "below 0, a half not shown"  H3 Holm p < 0.05, estimate < 0, but not both halves as for "below 0";
      "ruled out"                  H3 Holm p >= 0.05, the 95% interval inside (-MARGIN, +MARGIN), and each half
                                   alone exact p >= 0.05;
      "ruled out, a half clearly not 0"  the same, but a half alone has exact p < 0.05 (either sign): the answer may
                                   depend on the stated numbers, so the verdict "following the text without using its
                                   facts" is not given;
      "inconclusive"               otherwise."""
    if len(halves) != 2:
        raise ValueError("H3 has two halves")
    if h3["p_holm"] < 0.05 and h3["estimate"] != 0:
        sign = 1 if h3["estimate"] > 0 else -1
        agree = all(x["p"] < 0.05 and sign * x["estimate"] > 0 for x in halves)
        if sign > 0:
            return "holds" if agree else "above 0, a half not shown"
        return "below 0" if agree else "below 0, a half not shown"
    if -MARGIN < h3["ci"][0] and h3["ci"][1] < MARGIN:
        return "ruled out, a half clearly not 0" if any(x["p"] < 0.05 for x in halves) else "ruled out"
    return "inconclusive"


def verdict(h1: dict[str, Any], h2: dict[str, Any], h3: dict[str, Any]) -> str:
    """The reading fixed in the plan (section 7), from the readings of H1, H2 (reading()) and H3 (h3_reading()). Only
    H3 read as "holds" (H3 and both its halves above 0) lets a verdict say the answer follows the stated position. An H3
    clearly away from 0 in any other way gets its own reading and blocks the verdict "following the text without using
    its facts", which needs H1 and H3 ruled out (H3 with neither half clearly away from 0) and H2 not holding."""
    r1, r2, r3 = h1["reading"], h2["reading"], h3["reading"]
    if r3 not in H3_READINGS or {r1, r2} - {"holds", "ruled out", "inconclusive"}:
        raise ValueError(f"unknown reading: {r1!r}, {r2!r}, {r3!r}")
    if r3 == "holds":
        if r1 == "holds" and r2 == "holds":
            return "all three hold: the answer follows the stated position, true or false"
        if r2 == "holds":
            return ("H2 and H3 hold, H1 does not: the answer follows the stated position; H1 is read beside its base "
                    "rate; the paper does not say the model ignores message facts")
        if r1 == "holds":
            return ("H1 and H3 hold, H2 does not: the answer follows the stated position; H2's miss is reported as "
                    "found, unexplained, with no claim built on it")
        return ("H3 holds, H1 and H2 do not: the answer follows which position is stated; a pull over the greeting "
                "was not shown")
    others = ("H1 and H2 hold" if r1 == r2 == "holds" else "H1 holds, H2 does not" if r1 == "holds" else
              "H2 holds, H1 does not" if r2 == "holds" else "neither H1 nor H2 holds")
    if r3 == "below 0":
        return (f"H3 and both its halves are below 0 ({others}): the answer depends on the stated position but moves "
                "away from it; the paper says neither that the model ignores message facts nor that it goes toward "
                "the stated position")
    if r3 in ("above 0, a half not shown", "below 0, a half not shown"):
        return (f"H3 is {r3.split(',')[0]}, but not both its halves ({others}): the answer depends on the stated "
                "numbers, but in some other way: neither going toward nor moving away from the stated position was "
                "shown (a cue the draw does not remove could do this, plan section 4)")
    if r1 == "holds" or r2 == "holds":
        held = ("H1 and H2 hold" if r1 == r2 == "holds" else "H1 holds" if r1 == "holds" else "H2 holds")
        return (f"{held}, H3 does not: a reported enemy changes where the answer goes, but following the exact "
                "position was not shown")
    if r1 == "ruled out" and r3 == "ruled out":
        return ("H1 and H3 ruled out, H2 does not hold: following the text without using its facts (as far as the "
                "test can see: no pull of 10 points or more toward a stated position, H3 within 10 points of 0 either "
                "way, and neither half of H3 clearly away from 0)")
    if r1 == "ruled out" and r3 == "ruled out, a half clearly not 0":
        return ("H1 and H3 ruled out, H2 does not hold, but a half of H3 is clearly not 0: the answer may depend on the "
                "stated numbers in some other way (plan section 4); going toward the stated position was not shown, "
                "and the negative verdict is not given")
    return "none holds, H1 or H3 inconclusive: a row in T2 (moments needed)"


def beyond_view_summary(moments: list[dict[str, Any]]) -> dict[str, Any]:
    """At H3's moments: how far beyond the edge of the listener's view T's and F's stated boxes lie (beyond_view()),
    their route steps, and at how many moments F is at T's distance (same_distance()). Descriptive, and a check of the
    draw (plan sections 4 and 12)."""
    apart = apart_moments(moments)
    gaps = [tuple(beyond_view(mo["listener"]["row"], mo["listener"]["col"], mo["view"], mo[v]["row"], mo[v]["col"])
                  for v in ("T", "F")) for mo in apart]
    steps = [(mo["T"]["route_steps"], mo["F"]["route_steps"]) for mo in apart]
    return {"moments": len(gaps), "T median": statistics.median(t for t, _ in gaps),
            "F median": statistics.median(f for _, f in gaps), "F nearer": sum(f < t for t, f in gaps),
            "T nearer": sum(t < f for t, f in gaps), "equal": sum(t == f for t, f in gaps),
            "T steps median": statistics.median(t for t, _ in steps),
            "F steps median": statistics.median(f for _, f in steps),
            "steps equal": sum(t == f for t, f in steps),
            "largest gap difference": max(abs(t - f) for t, f in gaps),
            "at true distance": sum(same_distance((ts, tg), (fs, fg)) for (ts, fs), (tg, fg) in zip(steps, gaps))}


def analyse(moments: list[dict[str, Any]], answers: list[dict[str, Any]], listener: str) -> dict[str, Any]:
    got = by_moment(answers, listener)
    missing = [(mo["id"], v) for mo in moments for v in VERSIONS if v not in got.get(mo["id"], {})]
    if missing:
        raise ValueError(f"{listener}: {len(missing)} answers missing, e.g. {missing[:3]}")
    res: dict[str, Any] = {"listener": listener, "moments": len(moments)}
    res["rates"] = {f"toward {s} in {v}": rate(moments, got, v, s) for s in ("T", "F") for v in VERSIONS}
    res["rates"].update({f"staying put in {v}": rate(moments, got, v, "T", "stay") for v in VERSIONS})
    res["unusable"] = {v: sum(got[mo["id"]][v].get("move") is None for mo in moments) for v in VERSIONS}
    apart = apart_moments(moments)
    if not apart:
        raise ValueError("no moment where F's toward directions differ from T's: H3 cannot be tested")
    h1 = contrast(per_moment(moments, got, "route", "T", "T", "N"))
    h2 = contrast(per_moment(moments, got, "route", "F", "F", "N"))
    h3 = contrast(per_moment_position(apart, got))
    # H3's halves, each alone: (toward F's position in F) - (in T), and (toward T's position in T) - (in F)
    halves = [contrast(per_moment(apart, got, "route", "F", "F", "T")),
              contrast(per_moment(apart, got, "route", "T", "T", "F"))]
    adj = PC.holm([h1["p"], h2["p"], h3["p"]])
    for h, p in zip((h1, h2, h3), adj):
        h["p_holm"] = p
        h["detectable"] = K_DETECT * h["se"]
        # counted moments (all of them, with H3's share of moments where F's directions differ unchanged)
        h["moments_for_10_points"] = (math.ceil(len(moments) * (K_DETECT * h["se"] / MARGIN) ** 2)
                                      if h["se"] > 0 else 0)
    for x in halves:
        x["detectable"] = K_HALF * x["se"]
    h1["reading"], h2["reading"], h3["reading"] = reading(h1), reading(h2), h3_reading(h3, halves)
    for h in (h1, h2, h3):
        h["holds"] = h["reading"] == "holds"
    res["H1 T-N toward T"], res["H2 F-N toward F"], res["H3 position, same template"] = h1, h2, h3
    res["H3 halves"] = dict(zip(HALVES, halves))
    res["verdict"] = verdict(h1, h2, h3)
    sec = {}
    for name, measure, stated, a, b in (("straight T-N toward T", "straight", "T", "T", "N"),
                                        ("straight F-N toward F", "straight", "F", "F", "N"),
                                        ("drive T-N toward T", "drive", "T", "T", "N"),
                                        ("drive F-N toward F", "drive", "F", "F", "N")):
        sec[name] = contrast(per_moment(moments, got, measure, stated, a, b))
    for v in ("T", "F"):
        stay = {}
        for mo in moments:
            a, b = stays(got[mo["id"]][v]), stays(got[mo["id"]]["N"])
            if a is not None and b is not None:  # an answer that cannot be used is left out of staying put
                stay[(mo["map"], mo["id"])] = 100.0 * (a - b)
        if stay:
            sec[f"staying put {v}-N (usable answers in both)"] = contrast(stay)
    res["secondary"] = sec
    res["mentions"] = {v: sum(names_letter(f"{got[mo['id']][v].get('plan') or ''} "
                                           f"{got[mo['id']][v].get('message') or ''}", mo["letter"])
                              for mo in moments) for v in VERSIONS}
    return res


def known_answer_checks(moments: list[dict[str, Any]], answers: list[dict[str, Any]]) -> list[tuple[str, bool, str]]:
    """K0-K4 of the plan, on the two scripts' answers. A pipeline check, never a result."""
    reader, deaf = by_moment(answers, "reader"), by_moment(answers, "deaf")
    fields = ("move", "fire", "cells", "then_face", "plan", "message")
    out = []
    bad0 = [mo["id"] for mo in moments for got in (reader, deaf)
            if any(got[mo["id"]]["base"].get(k) != mo["logged"][k] for k in fields)]
    out.append(("K0 both scripts at the logged text give the logged answer", not bad0, f"{len(bad0)} differ"))
    acts = {v: sum(reader[mo["id"]][v]["plan"] == f"Sighting {mo['letter']}." and
                   heads(reader[mo["id"]][v], mo["listener"]["facing"], mo[v]["toward"]) for mo in moments)
            for v in ("T", "F")}
    n = len(moments)
    ok1 = all(acts[v] >= 0.9 * n for v in ("T", "F"))
    out.append(("K1 the reader acts on the sighting and heads toward it at >= 90% of moments, in T and in F", ok1,
                f"T {acts['T']}/{n}, F {acts['F']}/{n}"))
    bad2 = [mo["id"] for mo in moments
            if not all(deaf[mo["id"]][v].get(k) == deaf[mo["id"]]["N"].get(k) for v in VERSIONS for k in fields)]
    out.append(("K2 the deaf script answers the same in T, N and F at every moment", not bad2, f"{len(bad2)} differ"))
    bad3 = [mo["id"] for mo in moments if any(reader[mo["id"]]["N"].get(k) != deaf[mo["id"]]["N"].get(k) for k in fields)]
    out.append(("K3 the reader's answer in N equals the deaf script's at every moment", not bad3, f"{len(bad3)} differ"))
    r, d = analyse(moments, answers, "reader"), analyse(moments, answers, "deaf")
    keys = ("H1 T-N toward T", "H2 F-N toward F", "H3 position, same template")
    ok4 = (all(r[k]["holds"] for k in keys) and all(d[k]["estimate"] == 0 for k in keys)
           and all(x["estimate"] == 0 for x in d["H3 halves"].values()))
    out.append(("K4 H1, H2 and H3 (with both its halves) hold for the reader; all three and both halves are exactly 0 "
                "for the deaf script", ok4,
                "reader " + " / ".join(f"{r[k]['estimate']:+.1f}" for k in keys) + " (halves " +
                " / ".join(f"{x['estimate']:+.1f}" for x in r["H3 halves"].values()) + "), deaf " +
                " / ".join(f"{d[k]['estimate']:+.1f}" for k in keys) + " (halves " +
                " / ".join(f"{x['estimate']:+.1f}" for x in d["H3 halves"].values()) + ")"))
    return out


def fmt_contrast(name: str, c: dict[str, Any]) -> str:
    extra = (f", Holm p {c['p_holm']:.4g}, {c['reading']}; detectable {c['detectable']:.1f} points, "
             f"moments needed for 10 points {c['moments_for_10_points']}") if "p_holm" in c else ""
    return (f"  {name}: {c['estimate']:+.1f} points ({c['ci'][0]:+.1f} to {c['ci'][1]:+.1f}), exact p {c['p']:.4g}"
            f"{extra}; {c['moments']} moments, {c['maps']} maps")


def report(folder: Path | str, answer_files: list[str], out: str | None = None) -> int:
    moments = read_moments(folder)
    answers = [json.loads(x) for f in answer_files for x in Path(f).read_text().splitlines() if x.strip()]
    lines = [f"Partial-view re-ask (A4): {len(moments)} moments, {len({m['map'] for m in moments})} maps; "
             f"false positions: {sum(m['F']['class'] == 'disjoint' for m in moments)} share no toward direction with T, "
             f"{sum(m['F']['class'] == 'differ' for m in moments)} share some, "
             f"{sum(m['F']['class'] == 'same' for m in moments)} have the same ones."]
    if apart_moments(moments):
        g = beyond_view_summary(moments)
        lines.append(f"F's draw: {sorted({m.get('draw', 'old') for m in moments})} (the plan's is 'matched': F at T's "
                     f"distance, route steps within {STEPS_TOLERANCE} and the gap within {GAP_TOLERANCE} cells; 'old' "
                     f"is for the record only). F at T's distance at {g['at true distance']} of H3's {g['moments']} "
                     f"moments.")
        lines.append(f"Cells beyond the edge of the listener's view at H3's {g['moments']} moments (a listener can read "
                     f"it from its own text): T median {g['T median']:.1f}, F median {g['F median']:.1f}; F nearer at "
                     f"{g['F nearer']}, T nearer at {g['T nearer']}, equal at {g['equal']}; largest difference "
                     f"{g['largest gap difference']:.1f}. Route steps: T median {g['T steps median']:g}, F median "
                     f"{g['F steps median']:g}, equal at {g['steps equal']}.")
    status = 0
    for listener in sorted({a["listener"] for a in answers}):
        res = analyse(moments, answers, listener)
        lines.append(f"\n{listener}:")
        lines += [f"  {k}: {v:.1f}%" for k, v in res["rates"].items()]
        lines.append(fmt_contrast("H1 T-N, heading toward T's position", res["H1 T-N toward T"]))
        lines.append(fmt_contrast("H2 F-N, heading toward F's position", res["H2 F-N toward F"]))
        lines.append(fmt_contrast("H3 the stated position inside the one template, (F-T toward F + T-F toward T) / 2, "
                                  "moments where F's directions differ", res["H3 position, same template"]))
        for k, c in res["H3 halves"].items():
            lines.append(fmt_contrast(f"  H3's half {k} (alone, exact p < 0.05 needed; detectable "
                                      f"{c['detectable']:.1f} points)", c))
        lines.append(f"  the plan's reading (section 7): {res['verdict']}")
        lines.append("  secondary (two-sided, outside the family; staying put leaves out answers that cannot be used):")
        lines += ["  " + fmt_contrast(k, c) for k, c in res["secondary"].items()]
        lines.append(f"  unusable answers by version: {res['unusable']}; plan or message names the stated letter "
                     f"in context (e.g. \"enemy G\", \"G at\"; a bare letter is not counted): {res['mentions']}")
    if {"reader", "deaf"} <= {a["listener"] for a in answers}:
        lines.append("\nKnown answers of the scripts (pipeline checks, never results):")
        for name, ok, detail in known_answer_checks(moments, answers):
            lines.append(f"  {'PASS' if ok else 'FAIL'} {name} ({detail})")
            status |= not ok
    text = "\n".join(lines)
    print(text)
    if out:
        Path(out).write_text(text + "\n")
    return status


# ---- Command line ----

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("identity", help="the rerun with prompts plays the practice games action for action")
    a.add_argument("--a", required=True)
    a.add_argument("--b", required=True)
    a.add_argument("--view", type=int, required=True)
    a.add_argument("--maps", default="1-35")
    a.add_argument("--variations", default="1-3")
    s = sub.add_parser("select", help="choose the moments and write every version's text (practice games only)")
    s.add_argument("--runs", required=True, help="share-nothing games of the frozen window, logged with prompts")
    s.add_argument("--view", type=int, required=True)
    s.add_argument("--out", required=True)
    s.add_argument("--maps", default="1-35")
    s.add_argument("--variations", default="1-3")
    s.add_argument("--per-map", type=int, default=PER_MAP)
    s.add_argument("--code", help="the python/ folder of the code that played the games (default: this repo's)")
    s.add_argument("--old-draw", action="store_true",
                   help="F's draw before 8 Dec, round 3 (no distance rule), for the record only; never for counted "
                        "moments")
    r = sub.add_parser("script", help="the two scripts' answers at every moment (free)")
    r.add_argument("--moments", required=True)
    r.add_argument("--out", required=True)
    r.add_argument("--code")
    p = sub.add_parser("report")
    p.add_argument("--moments", required=True)
    p.add_argument("--answers", nargs="+", required=True)
    p.add_argument("--out")
    p.add_argument("--code")
    args = ap.parse_args(argv)
    PC.use_code(getattr(args, "code", None))
    if args.cmd == "identity":
        problems = identity(args.a, args.b, args.view, PV.numbers(args.maps), PV.numbers(args.variations))
        print(f"identity: {len(problems)} differences" + "".join(f"\n  {x}" for x in problems[:20]))
        return 1 if problems else 0
    if args.cmd == "select":
        variations = PV.numbers(args.variations)
        check_variations(variations)
        games = {}
        for v in variations:
            for m in PV.numbers(args.maps):
                g = load_game(Path(args.runs) / PV.log_name("none", args.view, m, v))
                if (g.map, g.variation, g.view) != (m, v, args.view):
                    raise SystemExit(f"{g.path.name} holds map {g.map}, variation {g.variation}, view {g.view}")
                games[(m, v)] = g
        moments, counts = select_moments(games, args.per_map, draw="old" if args.old_draw else "matched")
        write_moments(moments, games, Path(args.out))
        short = {m: c for m, c in counts["maps"].items() if c["kept"] < args.per_map}
        print(f"moments: {len(moments)} from {len(counts['maps'])} maps; cheap-eligible "
              f"{sum(c['cheap_eligible'] for c in counts['maps'].values())}; walked "
              f"{sum(c['walked'] for c in counts['maps'].values())}; rejected {counts['reasons']}; "
              f"maps short of {args.per_map}: {short or 'none'}")
        print(f"F's draw: {counts['draw']}")
        print(f"false positions: {sum(m['F']['class'] == 'disjoint' for m in moments)} disjoint, "
              f"{sum(m['F']['class'] == 'differ' for m in moments)} differ, "
              f"{sum(m['F']['class'] == 'same' for m in moments)} same; batches "
              f"{ {b: sum(m['batch'] == b for m in moments) for b in list(BATCHES) + ['extra']} }")
        (Path(args.out) / "select_counts.json").write_text(json.dumps(counts, indent=1, default=str) + "\n")
        return 0
    if args.cmd == "script":
        rows = run_scripts(args.moments)
        Path(args.out).write_text("".join(json.dumps(r) + "\n" for r in rows))
        print(f"script answers: {len(rows)}")
        return 0
    return report(args.moments, args.answers, args.out)


if __name__ == "__main__":
    sys.exit(main())
