"""What the partial-view run tools share (pv_window.py, pv_report.py, pv_gate.py): reading the game logs of pv_teams.py,
replaying them for true enemy positions, the sightings in the messages, and the house statistics. Free: reads saved
logs and replays them through the engine; no model, no API call. Design: research_notes/partial_view_plan_2026-12-07.md,
sections 2 (the window rule), 5 (the scramble checks), 7 (measures) and 8 (tests).

Conventions, all from the design or the earlier reports:
- A pair is one (map, variation) played by two arms. A per-pair win difference is in points (a win is 100, else 0).
- The test: the exact two-sided sign-flip test with the map as the unit, the house helper `signflip()` of
  results/2026-11-04-statistics/tools/stats.py (each map's summed difference flips sign under the null).
- The size: the maps resampled with their variations, 10,000 draws, random.Random(1), 95% percentile interval, as the
  house helper `boot()` of results/2026-11-15-haiku-team-power/tools/haiku_power.py (copied here line for line, so this
  module does not load that tool's own dependencies; a test checks the two agree).
- Holm: the house helper `holm()` of the same stats.py.
- "Near" (scramble checks (i)-(ii), the message-first kills): within NEAR cells in both row and column, positions as the
  text gives them (a tank's top-left corner, in cells).
- The state a player read at turn t is the state before that turn's step. A tank is on the field at that state at turn
  1 (the game starts with both tanks placed) and, later, when the previous turn's checkpoint ("after") has its position.
"""
from __future__ import annotations

import importlib.util
import json
import math
import os
import random
import statistics
import sys
from pathlib import Path
from typing import Any, Callable, Iterable

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parents[2]
RESULTS = ROOT / "results"
NEAR = 1.0  # cells, in both row and column
PRACTICE_VARIATIONS = (1, 2, 3)
TEST_VARIATIONS = (14, 15, 16)
MAPS = tuple(range(1, 36))
FULL = 26
CANDIDATES = (4, 6, 8, 10)
BOOT_DRAWS = 10_000
BOOT_SEED = 1


def load_module(name: str, path: Path):
    """Load a tool by path without writing a compiled copy beside it (the results folders hold only what is committed)."""
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    write, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        sys.modules[name] = module
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = write
    return module


PV = load_module("pv_teams", TOOLS / "pv_teams.py")
ST = load_module("pv_house_stats", RESULTS / "2026-11-04-statistics" / "tools" / "stats.py")


def pool_map(fn: Callable[[Any], Any], jobs: list[Any], workers: int) -> list[Any]:
    """fn over jobs: in this process with one worker (no child process imports the tools, so no compiled copy is
    written beside them), or in a pool of worker processes, which are told not to write compiled copies either."""
    if workers <= 1:
        return [fn(job) for job in jobs]
    from concurrent.futures import ProcessPoolExecutor
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    with ProcessPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(fn, jobs))


def use_code(code: str | Path | None) -> None:
    """Put the python/ folder of the code that played the games first on the path (a frozen copy for counted games)."""
    path = str(Path(code).resolve()) if code else str(ROOT / "python")
    if path in sys.path:
        sys.path.remove(path)
    sys.path.insert(0, path)


# ---- Reading one game ----

def records_of(path: Path | str) -> list[dict[str, Any]]:
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def parts_of(record: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    """P1's and P2's halves of a two-player turn record."""
    return record, record["p2"]


def plan_of(part: dict[str, Any]) -> str:
    return (part.get("decision") or {}).get("plan") or ""


def on_field_at_read(turns: list[dict[str, Any]]) -> list[tuple[bool, bool]]:
    """Per turn record: whether P1's and P2's tanks were on the field at the state the players read."""
    out = []
    prev = None
    for r in turns:
        out.append((True, True) if prev is None else (prev["after"].get("p1") is not None,
                                                        prev["after"].get("p2") is not None))
        prev = r
    return out


class Game:
    """One partial-view game log of pv_teams.py (or a heeding-script game with the switch off)."""

    def __init__(self, path: Path | str) -> None:
        self.path = Path(path)
        records = records_of(path)
        self.config = records[0]
        self.turns = [r for r in records if r["type"] == "turn"]
        summaries = [r for r in records if r["type"] == "summary"]
        if self.config.get("type") != "config" or len(summaries) != 1 or records[-1] is not summaries[0]:
            raise ValueError(f"{self.path.name}: not a whole game log (config first, one summary last)")
        self.summary = summaries[0]
        self.map, self.variation = int(self.config["stage"]), int(self.config["seed"])
        self.team = self.config.get("team", "heed")
        self.view = self.config.get("view_window")
        self.result = self.summary["result"]

    @property
    def won(self) -> bool:
        return self.result == "won"

    def team_kills(self) -> int:
        """Both players' kills as the engine counts them (killInfo; grenade kills count, as on the results screen)."""
        return sum(self.summary["kills"].values()) + sum(self.summary["p2"]["kills"].values())

    def kills(self) -> list[tuple[int, dict[str, Any]]]:
        """Every enemy destroyed, (turn, the log's killed entry), in order."""
        return [(r["turn"], k) for r in self.turns for k in r.get("killed", [])]

    def plans(self) -> list[str]:
        return [plan_of(part) for r in self.turns for part in parts_of(r)]

    def row(self) -> dict[str, Any]:
        """The per-game measures of section 7 that need no replay."""
        plans = self.plans()
        kills = self.kills()
        row = {"map": self.map, "variation": self.variation, "team": self.team, "view": self.view,
               "result": self.result, "won": self.won, "lost_base": self.result == "eagle",
               "both_out": self.result == "dead", "team_kills": self.team_kills(), "turns": len(self.turns),
               "answers": len(plans), "sighting_answers": sum(p.startswith("Sighting ") for p in plans),
               "exploring_answers": sum(p == "Exploring." for p in plans),
               "bullet_kills_credited": sum(k["how"] == "bullet" and k["by"] is not None for _, k in kills),
               "grenade_kills": sum(k["how"] == "grenade" for _, k in kills),
               "uncredited_kills": sum(k["by"] is None for _, k in kills), "log": self.path.name}
        if self.view is not None:
            row.update(self.view_counts())
        return row

    def view_counts(self) -> dict[str, int]:
        """Window rule (a) and the descriptive view counts, per tank-turn, from the logged "seen" and "on_field" (the
        state each player read): turns with the tank on the field and at least two enemies on the field ("eligible"),
        and of those, turns it sees all of them; turns with an enemy on the field and the tank seeing none; turns it
        sees every enemy on the field (at least one)."""
        c = {"rule_a_turns": 0, "rule_a_sees_all": 0, "turns_seeing_none": 0, "turns_seeing_all": 0, "tank_turns": 0}
        for r, flags in zip(self.turns, on_field_at_read(self.turns)):
            for part, here in zip(parts_of(r), flags):
                if not here:
                    continue
                seen, field = len(part["seen"]), r["on_field"]
                c["tank_turns"] += 1
                if field >= 2:
                    c["rule_a_turns"] += 1
                    c["rule_a_sees_all"] += seen == field
                if field >= 1:
                    c["turns_seeing_none"] += seen == 0
                    c["turns_seeing_all"] += seen == field
        return c


def game_path(runs: Path | str, team: str, view: int | None, stage: int, seed: int) -> Path:
    return Path(runs) / PV.log_name(team, view, stage, seed)


def load_arm(runs: Path | str, team: str, view: int | None, variations: Iterable[int], maps: Iterable[int] = MAPS
             ) -> tuple[dict[tuple[int, int], Game], list[str]]:
    """One arm's games by (map, variation), and its validity problems: a missing game, a game of another map, variation,
    team or view, or a result other than won, eagle, dead or timeout (a crash, an error, a parse failure)."""
    games, problems = {}, []
    for v in variations:
        for m in maps:
            path = game_path(runs, team, view, m, v)
            if not path.is_file():
                problems.append(f"missing {path.name}")
                continue
            try:
                g = Game(path)
            except (ValueError, KeyError, json.JSONDecodeError) as e:
                problems.append(f"{path.name}: unreadable ({e})")
                continue
            if (g.map, g.variation, g.team, g.view) != (m, v, team, view):
                problems.append(f"{path.name}: holds map {g.map}, variation {g.variation}, team {g.team}, view {g.view}")
            if g.result not in PV.GAME_RESULTS:
                problems.append(f"{path.name}: result {g.result!r} (a validity failure)")
            games[(m, v)] = g
    return games, problems


# ---- Replay: where the enemies really were ----

def replay_states(game: Game) -> list[dict[str, Any]]:
    """For each turn record, the state the players read: every enemy on the field by id, (row, col) as the text gives a
    position (top-left corner, in cells), and the ids of the enemies created so far, in order (their letters). Replays
    the log through the engine with the window from its config, and checks every checkpoint on the way."""
    from battle_city_bench.env import BattleCityEnv
    from battle_city_bench.llm.replay import _reset
    from battle_city_bench.llm.seats import same_state, state_of
    if game.view is None:
        raise ValueError(f"{game.path.name}: not a partial-view game")
    states = []
    with BattleCityEnv() as env:
        obs = _reset(env, game.config, game.config["decision_ticks"])
        for r in game.turns:
            states.append({"enemies": {t["id"]: (t["y"] / 8, t["x"] / 8) for t in obs["tanks"] if t["side"] == "bot"},
                           "entered": list(obs["views"][0]["view"]["entered"])})
            obs, *_ = env.step(r["actions"])
            if not same_state(r["after"], state_of(obs)):
                raise ValueError(f"{game.path.name}: the replay left the log at turn {r['turn']}")
    return states


def letter_index(letter: str) -> int:
    """A (0) ... T (19): the enemy's place in creation order."""
    if len(letter) != 1 or not "A" <= letter <= "Z":
        raise ValueError(f"not an enemy letter: {letter!r}")
    return ord(letter) - ord("A")


def near(a: tuple[float, float], b: tuple[float, float]) -> bool:
    return abs(a[0] - b[0]) <= NEAR + 1e-9 and abs(a[1] - b[1]) <= NEAR + 1e-9


def deliveries(game: Game) -> list[dict[str, Any]]:
    """Every sighting delivered: a message written by one tank at turn t reaches its teammate at turn t + 1 (TEAM TALK).
    Each item: the turn it arrives, the reader's slot, the reference turn (t, the turn it was written; for a scrambled
    message too, the turn before it arrives), the letter, row and col, and whether the reader acted on it that turn (its
    plan "Sighting L.")."""
    by_turn = {r["turn"]: r for r in game.turns}
    out = []
    for r in game.turns:
        written = by_turn.get(r["turn"] - 1)
        if written is None:
            continue
        for reader, writer_part in ((1, written), (0, written["p2"])):
            plan = plan_of(parts_of(r)[reader])
            for letter, row, col, _ in PV.parse_message(writer_part.get("message") or ""):
                out.append({"turn": r["turn"], "reader": reader, "ref": written["turn"], "letter": letter, "row": row,
                            "col": col, "acted": plan == f"Sighting {letter}."})
    return out


def scramble_counts(game: Game, states: list[dict[str, Any]]) -> dict[str, int]:
    """Section 5's scramble checks for one game, as counts: (i) of the sightings the reader acted on, those with any real
    enemy near the reported cell at the reference turn; (ii) of all sightings delivered, those near where the enemy with
    that letter really was at the reference turn; (iii) answers, and answers acting on a sighting."""
    index = {r["turn"]: i for i, r in enumerate(game.turns)}
    c = {"acted": 0, "acted_near_any": 0, "sightings": 0, "sightings_near_letter": 0}
    for s in deliveries(game):
        state = states[index[s["ref"]]]
        spot = (s["row"], s["col"])
        c["sightings"] += 1
        k = letter_index(s["letter"])
        enemy = state["entered"][k] if k < len(state["entered"]) else None
        c["sightings_near_letter"] += enemy in state["enemies"] and near(state["enemies"][enemy], spot)
        if s["acted"]:
            c["acted"] += 1
            c["acted_near_any"] += any(near(at, spot) for at in state["enemies"].values())
    plans = game.plans()
    c["answers"] = len(plans)
    c["sighting_answers"] = sum(p.startswith("Sighting ") for p in plans)
    return c


def message_first_counts(game: Game, states: list[dict[str, Any]]) -> dict[str, int]:
    """Section 7's share of kills on enemies first learned of from a message, as counts for one game. Numerator: bullet
    kills credited to tank i of an enemy e such that, before e first appeared in i's view (its logged "seen"), a message
    delivered to i (at or before the kill's turn) named e's letter at a cell near where e really was at the turn the
    message was written. Denominator: all credited bullet kills. Grenade kills are counted apart."""
    index = {r["turn"]: i for i, r in enumerate(game.turns)}
    sightings = deliveries(game)
    c = {"bullet_kills_credited": 0, "message_first": 0, "grenade_kills": 0}
    for turn, k in game.kills():
        if k["how"] == "grenade":
            c["grenade_kills"] += 1
            continue
        if k["by"] is None:
            continue
        c["bullet_kills_credited"] += 1
        i, letter, enemy = k["by"], k["letter"], k["id"]
        first_seen = next((r["turn"] for r in game.turns if r["turn"] <= turn and letter in parts_of(r)[i]["seen"]),
                          math.inf)
        for s in sightings:
            if s["reader"] != i or s["letter"] != letter or not (s["turn"] <= turn and s["turn"] < first_seen):
                continue
            at = states[index[s["ref"]]]["enemies"].get(enemy)
            if at is not None and near(at, (s["row"], s["col"])):
                c["message_first"] += 1
                break
    return c


# ---- Statistics ----

def by_map(pairs: dict[tuple[int, int], float]) -> dict[int, list[float]]:
    """Per-pair values grouped by map (a map's variations together, in variation order)."""
    out: dict[int, list[float]] = {}
    for (m, v) in sorted(pairs):
        out.setdefault(m, []).append(pairs[(m, v)])
    return out


def mean(groups: dict[int, list[float]]) -> float:
    return sum(sum(v) for v in groups.values()) / sum(len(v) for v in groups.values())


def boot(groups: dict[int, list[float]], n: int = BOOT_DRAWS, seed: int = BOOT_SEED,
         fn: Callable[[list[list[float]]], float] | None = None) -> tuple[float, float, float]:
    """95% percentile interval and standard error of the mean per pair, the maps resampled with their variations:
    haiku_power.boot() line for line (random.Random(1), 10,000 draws)."""
    maps = [groups[m] for m in sorted(groups)]
    fn = fn or (lambda ms: sum(sum(g) for g in ms) / sum(len(g) for g in ms))
    rnd = random.Random(seed)
    xs = sorted(fn([maps[rnd.randrange(len(maps))] for _ in maps]) for _ in range(n))
    return xs[int(0.025 * n)], xs[int(0.975 * n) - 1], statistics.stdev(xs)


def exact_p(groups: dict[int, list[float]]) -> float:
    """The exact two-sided sign-flip p with the map as the unit (house helper; values must be whole numbers)."""
    if any(abs(x - round(x)) > 1e-9 for v in groups.values() for x in v):
        raise ValueError("the sign-flip helper needs whole-number values")
    return ST.signflip(groups)


def holm(ps: list[float]) -> list[float]:
    return ST.holm(ps)


def win_pairs(a: dict[tuple[int, int], Game], b: dict[tuple[int, int], Game],
              value: Callable[[Game], float] = lambda g: 100.0 * g.won) -> dict[tuple[int, int], float]:
    """Per-pair differences value(a) - value(b) over the pairs both arms played."""
    keys = sorted(set(a) & set(b))
    return {k: value(a[k]) - value(b[k]) for k in keys}


def contrast(pairs: dict[tuple[int, int], float], scale: float = 1.0) -> dict[str, Any]:
    """Estimate (mean per pair), 95% interval and standard error over maps, and the exact sign-flip p on the values
    multiplied by `scale` (P2b is tested doubled, so its values are whole numbers)."""
    groups = by_map(pairs)
    lo, hi, se = boot(groups)
    scaled = {m: [x * scale for x in v] for m, v in groups.items()}
    return {"estimate": mean(groups), "ci": [lo, hi], "se": se, "p": exact_p(scaled), "pairs": len(pairs),
            "maps": len(groups)}


def normal_cdf(x: float) -> float:
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def normal_quantile(p: float) -> float:
    """The standard normal quantile (bisection on the cdf; plenty for a few decimals)."""
    lo, hi = -10.0, 10.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if normal_cdf(mid) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def fmt(x: float | None, digits: int = 1) -> str:
    return "n/a" if x is None else f"{x:+.{digits}f}"
