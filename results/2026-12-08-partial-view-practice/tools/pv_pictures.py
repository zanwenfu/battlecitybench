"""Pictures of the partial view for the user (research_notes/partial_view_plan_2026-12-07.md, section 2, step 7: "the
user is shown R, the visibility choices of this section and viewer pictures of each tank's window"). Free: replays one
practice share game through the engine and replays it again with its turn texts logged; no model, no API call.

It picks one moment of one practice share game played at the chosen R: the first turn (from turn 20 on) at which both
tanks are on the field, at least three enemies are on the field, the two tanks see different enemies, and at least one
enemy is seen by neither. It then draws:
  windows_by_size.png    the same moment four times, with each tank's window drawn at R = 4, 6, 8 and 10 (the game
                         itself was played at the chosen R; the other sizes are drawn around the same tank positions);
  window_chosen.png      the same moment at the chosen R, larger, each enemy marked by which tank sees it;
  turn_text_chosen.png   P1's turn text at that moment, exactly as the turn-text code renders it (also as .txt), from a
                         replay of the same game with its texts logged; the replay must repeat the practice game's
                         actions turn for turn, or the tool stops.
The scramble and the reader are not drawn.

usage (repo root): python3 -I -B results/2026-12-08-partial-view-practice/tools/pv_pictures.py --runs RUNS --view R
                   --map M --variation V --out PICTURES_DIR --scratch DIR
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "python"))
sys.dont_write_bytecode = True

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.patches as patches  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

from battle_city_bench.env import BattleCityEnv  # noqa: E402
from battle_city_bench.llm.replay import _reset  # noqa: E402
from battle_city_bench.llm.run import run_episode  # noqa: E402
from battle_city_bench.llm.seats import same_state, state_of  # noqa: E402

_spec = importlib.util.spec_from_file_location("pv_teams", REPO / "results/2026-12-07-partial-view/tools/pv_teams.py")
PV = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(PV)

CELL = 8
CANDIDATES = (4, 6, 8, 10)
TERRAIN = {"#": "#b5562f", "@": "#8a8f99", "~": "#3d7fd6", ":": "#d8eef7", "%": "#3f8f3a", ".": "#111418"}
P_COLORS = ("#f2c200", "#38c172")  # P1 yellow, P2 green (as in the replay viewer)
ENEMY = "#e5484d"


def records(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def window_box(tank: dict, cells: int) -> tuple[float, float, float, float]:
    """Section 2's window in px (x0, y0, x1, y1), not cut."""
    x, y = tank["x"], tank["y"]
    return x - CELL * cells, y - CELL * cells, x + 16 + CELL * cells, y + 16 + CELL * cells


def find_moment(log: Path) -> tuple[int, list[dict]]:
    """Replay the log; return the chosen turn and, per turn, the observation the players read."""
    recs = records(log)
    config, turns = recs[0], [r for r in recs if r["type"] == "turn"]
    states = []
    with BattleCityEnv() as env:
        obs = _reset(env, config, config["decision_ticks"])
        for r in turns:
            states.append(obs)
            obs, *_ = env.step(r["actions"])
            if not same_state(r["after"], state_of(obs)):
                raise SystemExit(f"the replay left the log at turn {r['turn']}")
    for i, (r, obs) in enumerate(zip(turns, states)):
        if r["turn"] < 20:
            continue
        players = [t for t in obs["tanks"] if t["side"] == "player"]
        enemies = [t for t in obs["tanks"] if t["side"] == "bot"]
        s1, s2 = set(r["seen"]), set(r["p2"]["seen"])
        letters = {chr(65 + k) for k in range(len(obs["views"][0]["view"]["entered"]))}
        on_field = {letter_of(obs, t) for t in enemies}
        if len(players) == 2 and len(enemies) >= 3 and s1 != s2 and on_field - s1 - s2 and on_field <= letters:
            return i, states
    raise SystemExit("no turn fits; choose another game")


def letter_of(obs: dict, tank: dict) -> str:
    return chr(65 + obs["views"][0]["view"]["entered"].index(tank["id"]))


def in_window(tank: dict, other: dict, cells: int) -> bool:
    """Section 2's box rule: any part of the enemy's 16 x 16 px box overlaps the (uncut) window; touching does not count."""
    x0, y0, x1, y1 = window_box(tank, cells)
    return other["x"] < x1 and other["x"] + 16 > x0 and other["y"] < y1 and other["y"] + 16 > y0


def seen_at(obs: dict, cells: int) -> tuple[set, set]:
    """The letters each player tank would see at this window size (P1, P2), from the window rule."""
    players = sorted((t for t in obs["tanks"] if t["side"] == "player"), key=lambda t: t["id"])
    enemies = [t for t in obs["tanks"] if t["side"] == "bot"]
    return tuple({letter_of(obs, e) for e in enemies if in_window(p, e, cells)} for p in players)


def draw(ax, obs: dict, cells: int, seen: tuple[set, set], title: str, big: bool = False) -> None:
    terrain = obs["terrain"]
    n = len(terrain)  # 52 quarters of 4 px
    for r in range(n):
        for c in range(n):
            ax.add_patch(patches.Rectangle((c / 2, r / 2), 0.5, 0.5, color=TERRAIN.get(terrain[r][c], "#555555"), lw=0))
    eagle = obs.get("eagle")
    if eagle:
        ax.add_patch(patches.Rectangle((eagle["x"] / CELL, eagle["y"] / CELL), 2, 2, color="#d9a400" if not
                                       eagle["broken"] else "#555555", lw=0))
        ax.text(eagle["x"] / CELL + 1, eagle["y"] / CELL + 1, "eagle", ha="center", va="center",
                fontsize=7 if big else 4.5, color="black", weight="bold")
    players = sorted((t for t in obs["tanks"] if t["side"] == "player"), key=lambda t: t["id"])
    for t in obs["tanks"]:
        x, y = t["x"] / CELL, t["y"] / CELL
        if t["side"] == "player":
            slot = players.index(t)
            ax.add_patch(patches.Rectangle((x, y), 2, 2, color=P_COLORS[slot], lw=0))
            ax.text(x + 1, y + 1, f"P{slot + 1}", ha="center", va="center", fontsize=8 if big else 5, color="black",
                    weight="bold")
        else:
            letter = letter_of(obs, t)
            by = [i for i in (0, 1) if letter in seen[i]]
            face = ENEMY if by else "#7a2a2d"
            ax.add_patch(patches.Rectangle((x, y), 2, 2, color=face, lw=0))
            label = letter + ("" if not big else ("  seen by " + " and ".join(f"P{i + 1}" for i in by) if by
                                                    else "  seen by neither"))
            ax.text(x + 1, y + 1, letter, ha="center", va="center", fontsize=9 if big else 6, color="white",
                    weight="bold")
            if big:
                left = x > 20
                ax.text(x - 0.3 if left else x + 2.3, y + 1, label[1:].strip(), ha="right" if left else "left",
                        va="center", fontsize=8, color="white", bbox=dict(facecolor="black", alpha=0.6, lw=0, pad=1))
    for b in obs["bullets"]:
        ax.add_patch(patches.Circle(((b["x"] + 1.5) / CELL, (b["y"] + 1.5) / CELL), 0.25, color="white", lw=0))
    for slot, t in enumerate(players):
        x0, y0, x1, y1 = window_box(t, cells)
        x0, y0, x1, y1 = max(x0, 0) / CELL, max(y0, 0) / CELL, min(x1, 208) / CELL, min(y1, 208) / CELL
        ax.add_patch(patches.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec=P_COLORS[slot], lw=2.5 if big else 1.8,
                                       ls="-" if slot == 0 else "--"))
    ax.set_xlim(0, 26)
    ax.set_ylim(26, 0)
    ax.set_aspect("equal")
    ax.set_xticks(range(0, 27, 2))
    ax.set_yticks(range(0, 27, 2))
    ax.tick_params(labelsize=7 if big else 5)
    ax.set_title(title, fontsize=11 if big else 8)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", required=True)
    ap.add_argument("--view", required=True, type=int)
    ap.add_argument("--map", type=int, default=1)
    ap.add_argument("--variation", type=int, default=1)
    ap.add_argument("--out", required=True)
    ap.add_argument("--scratch", required=True, help="folder for the replay log with turn texts")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    log = Path(args.runs) / PV.log_name("share", args.view, args.map, args.variation)
    i, states = find_moment(log)
    turns = [r for r in records(log) if r["type"] == "turn"]
    rec, obs = turns[i], states[i]
    seen = (set(rec["seen"]), set(rec["p2"]["seen"]))
    where = f"map {args.map}, practice variation {args.variation}, share team, turn {rec['turn']}"

    if seen_at(obs, args.view) != seen:
        raise SystemExit(f"the window rule drawn here gives {seen_at(obs, args.view)}, the log says {seen}")
    fig, axes = plt.subplots(2, 2, figsize=(10, 11.6))
    for ax, cells in zip(axes.flat, CANDIDATES):
        mark = " (the chosen size)" if cells == args.view else ""
        s1, s2 = seen_at(obs, cells)
        draw(ax, obs, cells, (s1, s2), f"R = {cells}: window {2 * cells + 2} cells wide{mark}\n"
             f"P1 sees {', '.join(sorted(s1)) or 'none'}; P2 sees {', '.join(sorted(s2)) or 'none'}")
    fig.suptitle(f"Each tank's window at the four candidate sizes, at one moment ({where}).\nP1: yellow, solid "
                 f"outline; P2: green, dashed. Bright red: an enemy inside at least one window at that size; dark red: "
                 f"inside neither.\nThe game was played at R = {args.view}; the other sizes are drawn around the same "
                 f"tank positions.", fontsize=9)
    fig.tight_layout(rect=(0, 0, 1, 0.94), h_pad=4.5)
    fig.savefig(out / "windows_by_size.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8.5, 9))
    draw(ax, obs, args.view, seen, f"The chosen size, R = {args.view} (window {2 * args.view + 2} cells wide); {where}",
         big=True)
    fig.text(0.5, 0.015, "P1: yellow, solid window; P2: green, dashed window. The map's terrain, the eagle and the "
             "teammate's tank are always visible.", ha="center", fontsize=8)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(out / "window_chosen.png", dpi=150)
    plt.close(fig)

    # P1's turn text at that moment: replay the same game with texts logged, up to that turn.
    scratch = Path(args.scratch)
    scratch.mkdir(parents=True, exist_ok=True)
    again = scratch / f"texts_{log.name}"
    players = tuple(PV.TeamScript("share", slot) for slot in (0, 1))
    run_episode(players[0], p2=players[1], stage=str(args.map), seed=args.variation, decision_ticks=30, max_seconds=180,
                assist=True, log_path=again, log_prompts=True, progress_every=0, max_turns=rec["turn"], talk=True,
                view_window=args.view, config={"team": "share"})
    replayed = [r for r in records(again) if r["type"] == "turn"]
    for a, b in zip(replayed, turns):
        if a["actions"] != b["actions"] or a["turn"] != b["turn"]:
            raise SystemExit(f"the replay with texts left the practice game at turn {a['turn']}")
    if len(replayed) != rec["turn"]:
        raise SystemExit("the replay with texts stopped early")
    text = replayed[-1]["prompt"]
    (out / "turn_text_chosen.txt").write_text(text + "\n", encoding="utf-8")
    import textwrap
    lines = []  # long lines wrapped for the picture only (marked with a leading "  > "); the .txt keeps the exact text
    for line in text.splitlines():
        lines += textwrap.wrap(line, 150, subsequent_indent="  > ", drop_whitespace=False) or [""]
    height = 0.125 * len(lines) + 0.9
    fig = plt.figure(figsize=(11, height))
    fig.text(0.01, 1 - 0.15 / height, f"P1's turn text at the same moment ({where}, R = {args.view}), exactly as the "
             f"scripts read it.\nLong lines are wrapped here and marked >; the .txt file has the exact text.", va="top", ha="left", fontsize=9, weight="bold")
    fig.text(0.01, 1 - 0.65 / height, "\n".join(lines), va="top", ha="left", family="monospace", fontsize=7,
             linespacing=1.25)
    fig.savefig(out / "turn_text_chosen.png", dpi=130)
    plt.close(fig)
    info = {"log": log.name, "turn": rec["turn"], "map": args.map, "variation": args.variation, "view": args.view,
            "seen_p1": sorted(seen[0]), "seen_p2": sorted(seen[1]),
            "on_field": sorted(letter_of(obs, t) for t in obs["tanks"] if t["side"] == "bot"),
            "texts_replay_matches_practice_actions": True}
    (out / "pictures.json").write_text(json.dumps(info, indent=1) + "\n")
    print(json.dumps(info))
    return 0


if __name__ == "__main__":
    sys.exit(main())
