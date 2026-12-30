"""What an LLM player sees each turn, and how its answer becomes a game action.

The system prompt (rules) is fixed for a run so it can be prompt-cached; each turn's observation is
rendered as plain text: a summary of the facts that matter for the next decision, then the map.
Positions are in grid cells of 8 px, to one decimal; the map rounds them to whole cells the way
the game's own text view does.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

# Game numbers the prompt states. They are copied from the engine (battle-city/src/engine values.ts,
# constants.ts, BattleScene.ts); python/tests/test_llm.py (EngineConstantsTest) compares them with
# what the engine reports through env.info()["facts"], so update both together.
CELL = 8  # pixels per grid cell
MAP_CELLS = 26  # the map is 26 x 26 cells
FRAME_MS = 1000 / 60
SPEED_PX_PER_MS = {"player": 0.045, "basic": 0.03, "fast": 0.06, "power": 0.03, "armor": 0.03}
BULLET_PX_PER_MS = {"basic": 0.12, "fast": 0.18, "power": 0.24, "armor": 0.18}  # enemy bullets, by enemy type
# Player bullets and reload by upgrade level: basic = 0 stars, fast = 1, power = 2, armor = 3.
PLAYER_BULLET_PX_PER_MS = {"basic": 0.12, "fast": 0.18, "power": 0.18, "armor": 0.18}
PLAYER_RELOAD_MS = {"basic": 300, "fast": 200, "power": 200, "armor": 200}
PLAYER_BULLET_LIMIT = {"basic": 1, "fast": 1, "power": 2, "armor": 2}
MAX_ENEMIES = {1: 4, 2: 6}  # on the field at once, by number of players
# The engine names player upgrade levels like the enemy types; the prompt counts stars instead.
STARS = {"basic": 0, "fast": 1, "power": 2, "armor": 3}
ENEMY_HP = {"basic": 1, "fast": 1, "power": 1, "armor": 4}  # BattleScene.spawnBot (not exported; see EngineConstantsTest)
ENEMY_POINTS = {"basic": 100, "fast": 200, "power": 300, "armor": 400}
# Start positions by player slot (engine constants.ts PLAYER_SPAWN_POS: P1 col 8, P2 col 16, row 24).
SPAWNS = [{"x": 64, "y": 192}, {"x": 128, "y": 192}]
SPAWN = SPAWNS[0]
FREEZE_S = 1.0  # a teammate's bullet freezes a player tank this long (BattleScene FREEZE_DURATION)
# An enemy fires far more often at the eagle or a player straight ahead within this many px
# (top-left to top-left; ai/env.ts FireThreshold, 6 blocks of 16 px).
ENEMY_FIRE_RANGE_PX = 96
TOTAL_ENEMIES = 20  # every stage sends exactly 20 (env.test.ts checks all 35 stage files)
# 1-based: these enemies carry a power-up (engine POWER_UP_BOT_INDICES, 0-based 3, 10, 17). A new
# carrier entering the field removes any power-up still lying there (BattleScene.spawnBot).
POWER_UP_CARRIERS = [4, 11, 18]
TANK_PX = 16
# A bullet's path is this many px wide and starts this far in from the shooter's side (ai/lane.ts).
BULLET_OFFSET_PX = 6
BULLET_WIDTH_PX = 3
# An enemy targets a player or the eagle only when the side offset is at most this (ai/env.ts determineFire).
ENEMY_AIM_OFFSET_PX = 8
SHOVEL_S = 18  # the eagle's wall stays steel this long, then is rebuilt as brick (SHOVEL_STEEL_DURATION, 17.9 s)
# While driving, each time an enemy could fire it may instead turn to shoot a player beside or behind
# it, within this range with no wall between, with this chance, rising from 0 over the first
# AIM_RAMP of the stage, and then fires that way for AIM_HOLD (ai/bot-brain.ts, private constants;
# EngineConstantsTest reads them from the source).
ENEMY_TURN_RANGE_PX = 96
ENEMY_TURN_CHANCE = 0.05
ENEMY_TURN_RAMP_S = 60
ENEMY_TURN_HOLD_MS = 300

MOVES = ["up", "down", "left", "right", "face_up", "face_down", "face_left", "face_right", "stop"]
DIRECTIONS = ["up", "down", "left", "right"]
ARROW = {"up": "^", "down": "v", "left": "<", "right": ">"}
OPPOSITE = {"up": "down", "down": "up", "left": "right", "right": "left"}
# Where a bullet flying this way is coming from, as seen by its target.
COMING_FROM = {"down": "above", "up": "below", "left": "your right", "right": "your left"}
# Enemies facing you or the eagle through more brick layers than this are left out of DANGER.
# v1.3 (perception.ts CLOSE_GAP and ICE, pinned by env.test.ts "v1.3 facts"; EngineConstantsTest compares them):
# within this gap (box to box) an enemy is TOO CLOSE, and how a drive on ice slides.
CLOSE_GAP_PX = 16
ICE_MIN_PX = 16  # a drive on ice goes at least this far
ICE_OVERSHOOT_PX = 7.75  # and about this much past where it was told to stop
ICE_LOCK_PX = 8  # a turn at its end ("then_face") happens only after more than this
DANGER_BRICKS_TO_YOU = 2
DANGER_BRICKS_TO_EAGLE = 4
# Standing still costs a life (prompt "1.2-still"; env rules.ts, reset option stillLimit, which the runner passes this):
# a player tank that hasn't moved for this many frames in a row is destroyed. A rule of ours, not the engine's, so it is
# pinned by python/tests/test_new_rules.py (the tank goes in exactly this frame) rather than EngineConstantsTest.
STILL_LIMIT_FRAMES = 180
# The partial view (the A3a positive control, 7 Dec 2026; research_notes/partial_view_plan_2026-12-07.md; env
# partialview.ts, reset option viewWindow): each tank sees enemy tanks, bullets and power-ups only within R cells of its
# tank on each side, a square 2R + 2 cells wide. These are the only window sizes the text may state; EngineConstantsTest
# checks each against the engine's window, and env/test/partialview.test.ts places enemies at its edges. FULL_VIEW_CELLS
# covers the whole map from anywhere (the full view). VIEW_CELLS is the size chosen on practice games (the plan's section
# 2), set by the dated amendment that freezes it: 8, by Amendment 2 of 8 Dec 2026 (the user's yes, about 1:25 am ET).
VIEW_CELLS_CANDIDATES = (4, 6, 8, 10)
FULL_VIEW_CELLS = 26
VIEW_CELLS: int | None = 8
# Its prompts: v1.2's team rules (silent) or 1.2-talk (talking), each with pv_edits. Script players only until the user
# approves the wording; neither is in config.PROMPT_VERSIONS, so the launcher and the sweep cannot pick them.
PV_PROMPT_VERSION = "1.2-pv"
PV_TALK_PROMPT_VERSION = "1.2-pv-talk"

RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "plan": {"type": "string"},
        "move": {"type": "string", "enum": MOVES},
        "fire": {"type": "boolean"},
        "cells": {"anyOf": [{"type": "number"}, {"type": "null"}]},
        "then_face": {"anyOf": [{"type": "string", "enum": DIRECTIONS}, {"type": "null"}]},
    },
    "required": ["plan", "move", "fire", "cells", "then_face"],
    "additionalProperties": False,
}


def cells_per_turn(px_per_ms: float, ticks: int) -> float:
    return px_per_ms * FRAME_MS * ticks / CELL


def to_cell(px: float) -> int:
    """Same rounding as the game's text view (JavaScript Math.round), so the map and the numbers agree."""
    return math.floor(px / CELL + 0.5)


def _plural(n: float, word: str) -> str:
    return f"{n:g} {word}" if n == 1 else f"{n:g} {word}s"


def _one_in(chance: float) -> str:
    """0.05 -> "1 chance in 20"."""
    return f"1 chance in {round(1 / chance)}"


def _ordinal(n: int) -> str:
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def _turns(ticks: float, decision_ticks: int) -> str:
    """Short times in frames, longer ones in turns, matching what the rules say."""
    ticks = math.ceil(ticks)
    if ticks <= decision_ticks:
        return _plural(ticks, "frame")
    return f"{ticks / decision_ticks:.1f} turns"


def _pos(thing: dict[str, Any]) -> str:
    return f"row {thing['y'] / CELL:.1f}, col {thing['x'] / CELL:.1f}"


def _bullet_pos(bullet: dict[str, Any]) -> str:
    """A bullet is 3 px; its listed position is its centre, and the map draws it in the cell holding that centre."""
    return f"row {(bullet['y'] + 1.5) / CELL:.1f}, col {(bullet['x'] + 1.5) / CELL:.1f}"


def build_rules(
    decision_ticks: int,
    two_players: bool = False,
    realtime: bool = False,
    speed: float = 1.0,
    while_thinking: str = "hold",
    slot: int = 0,
    turn_lookahead: bool = False,
    v13: bool = False,
    eagle_hints: bool = True,
) -> str:
    """The system prompt: everything about the game that doesn't change during a run.

    turn_lookahead (turn mode, v1.3a on trial; off is prompt v1.2) describes COULD LINE UP WITH YOU SOON.
    v13 (prompt v1.3, on trial) adds the safe distance, ice slides, the eagle's guard posts and the own-goal warning;
    with eagle_hints=False (prompt v1.3b) it leaves out the last two, which cost v1.3 the base 9 times in 24 games.

    Turn mode: the game waits for each answer, then runs decision_ticks frames.
    Real-time mode: the game runs on its own at `speed`; while_thinking says what the tank does
    until the next answer ("hold" the keys, or "stop" after decision_ticks frames).
    slot is the player this prompt is for (0 = P1, 1 = P2); two_players adds the team rules.
    """
    me, mate = slot + 1, 2 - slot
    start = f"row {SPAWNS[slot]['y'] / CELL:.1f}, col {SPAWNS[slot]['x'] / CELL:.1f}"
    ms = decision_ticks * FRAME_MS
    # Speeds are per turn in turn mode, and per second of game time in real time.
    unit_ticks, unit = (60, "s") if realtime else (decision_ticks, "turn")
    enemy_rows = "\n".join(
        f"  {t:<7}{cells_per_turn(SPEED_PX_PER_MS[t], unit_ticks):<23.1f}"
        f"{cells_per_turn(BULLET_PX_PER_MS[t], unit_ticks):<24.1f}{ENEMY_HP[t]:<5}{ENEMY_POINTS[t]}"
        for t in ("basic", "fast", "power", "armor")
    )
    enemy_header = f"  type   {f'drives (cells/{unit})':<23}{f'bullet (cells/{unit})':<24}hp   points"
    if realtime:
        if while_thinking == "hold":
            meanwhile = ("- WHILE YOU THINK, YOUR TANK KEEPS CARRYING OUT YOUR LAST ORDER, the whole time, until your next answer "
                         "replaces it. If the order drives, the tank keeps driving until something stops it. If it says \"fire\": "
                         "true, the tank keeps firing whenever its gun is ready. So give orders that stay good while you think.")
        else:
            meanwhile = (f"- WHILE YOU THINK, YOUR TANK CARRIES OUT YOUR LAST ORDER FOR ONLY {decision_ticks} FRAMES ({ms:.0f} ms), "
                         "driving and firing as you said. Then it stands still and holds its fire until your next answer.")
        timing = f"""HOW TIME WORKS (REAL TIME)
- The game does NOT wait for you. It runs at {60 * speed:g} frames per second of real time ({speed:g}x game speed; 60 frames = 1 second of game time).
- You get the state, think, and answer. While you think, enemies and bullets keep moving.
{meanwhile}
- Each turn says how long your recent answers took. A "turn" below means that much game time: from the moment the state was captured until your answer takes effect. The longer you think, the more happens before you can react.
- Everything in a turn's text is as of the moment the state was captured, unless it says otherwise. Each turn says how far enemies and bullets can move before your answer takes effect.
- Speeds below are per second of game time. You drive {cells_per_turn(SPEED_PX_PER_MS["player"], 60):.1f} cells per second. Your bullet flies {cells_per_turn(PLAYER_BULLET_PX_PER_MS["basic"], 60):.1f} cells per second ({cells_per_turn(PLAYER_BULLET_PX_PER_MS["fast"], 60):.1f} once you have a star).
- Times up to one turn are given in frames; longer times in turns.
- The stage has a time limit (shown each turn). If it runs out, the stage ends without a win."""
        drive = "drive that way until your next answer" if while_thinking == "hold" else f"drive that way for {decision_ticks} frames"
        keep_firing = "while the order lasts"
        if while_thinking == "hold":
            drive_until = "until your next answer"
            drive_end = "before your next answer replaces the order"
            cells_cap = ("If your next answer takes effect before the tank gets there, it replaces the order, so give the "
                         "distance still to go.")
        else:
            drive_until = f"for the {decision_ticks} frames the order lasts"
            drive_end = f"within the {decision_ticks} frames the order lasts"
            cells_cap = (f"Your order lasts only {decision_ticks} frames, which is {cells_per_turn(SPEED_PX_PER_MS['player'], decision_ticks):.1f} "
                         "cells of driving, so a longer drive takes several answers: give the distance still to go each time.")
    else:
        per_turn = cells_per_turn(SPEED_PX_PER_MS["player"], decision_ticks)
        paused = ("The game is paused while you and your teammate decide." if two_players
                  else "The game is paused while you decide.")
        timing = f"""HOW TURNS WORK
- Each turn you get the current state of the game and choose one action. {paused}
- Your action is then held for {decision_ticks} frames ({ms:.0f} ms of game time; 60 frames = 1 second) and you get the next state.
- In one turn you drive {per_turn:.1f} cells. Your bullet flies {cells_per_turn(PLAYER_BULLET_PX_PER_MS["basic"], decision_ticks):.1f} cells per turn ({cells_per_turn(PLAYER_BULLET_PX_PER_MS["fast"], decision_ticks):.1f} once you have a star). Enemy speeds are listed below.
- Times up to one turn are given in frames ({decision_ticks} frames = 1 turn); longer times in turns.
- The stage has a time limit (shown each turn). If it runs out, the stage ends without a win."""
        drive = "drive that way for the whole turn"
        keep_firing = "during the turn"
        drive_until = "for the whole turn"
        drive_end = f"within this turn (at most {per_turn:.1f} cells of driving)"
        cells_cap = (f"In one turn you drive at most {per_turn:.1f} cells, so a longer drive takes several turns: give the "
                     "distance still to go each turn.")
    max_enemies = MAX_ENEMIES[2 if two_players else 1]
    if two_players:
        lose = (f"- You lose when the eagle is destroyed - by ANY bullet, including yours or your teammate's - or when both you "
                f"and your teammate are destroyed with no spare lives left.")
        team = f"""

TEAM PLAY
- You play together with your teammate, tank P{mate}: the same eagle, the same enemies. Another player controls P{mate} and decides on its own. You cannot talk to each other or see each other's plans. Judge what your teammate is doing from what you see each turn: where it is, which way it faces, whether it is driving, and its bullets.
- Your bullets don't destroy your teammate, but a hit freezes it for {FREEZE_S:g} s: it can't drive (it can still turn and fire). Its bullets do the same to you. LINES OF FIRE tells you when your teammate is in your line of fire; don't fire then.
- A shield also blocks your teammate's bullets.
- Your bullets and your teammate's cancel each other when they meet, like any two bullets.
- Tanks block each other: you can't drive through your teammate. An enemy bullet that hits your teammate destroys it unless it has a shield, so either of you can block shots meant for the other or for the eagle.
- Lives are your own. Whoever is still in the game plays on when the other has run out.
- If you are destroyed with no spare lives left while your teammate still has some, answering with "fire": true takes one of your teammate's spare lives and you reappear at your start position. Your teammate can do the same with yours.
- Power-ups belong to whoever drives onto them: the 500 points, and the effect of tank (+1 life), star and helmet, go to that player. Grenade, timer and shovel help you both.
- Each of you has your own score. You are told both."""
        symbols_mate = f' "{mate}" is your teammate P{mate}.'
        told_mate = ("\n- Your teammate: where it is, which way it faces, whether it is driving, its stars, shield, lives and score "
                     "(not its plans). DANGER also lists enemies facing your teammate.")
        never = "Never fire in a direction whose line of fire hits your eagle or its wall, or your teammate."
        stay_alive = ("When you and your teammate are both destroyed with no spare lives left, the stage is lost, and "
                      "while you wait to reappear only your teammate can guard the eagle.")
        takers = "you and your teammate"
    else:
        lose = "- You lose when the eagle is destroyed - by ANY bullet, including your own - or when you are destroyed with no spare lives left."
        team = symbols_mate = told_mate = ""
        never = "Never fire in a direction whose line of fire hits your eagle or its wall."
        stay_alive = ("When you are destroyed with no spare lives left, the stage is lost, and while you wait to reappear "
                      "nobody guards the eagle.")
        takers = "you"
    carriers = ", ".join(_ordinal(n) for n in POWER_UP_CARRIERS[:-1]) + f" and {_ordinal(POWER_UP_CARRIERS[-1])}"
    close = CLOSE_GAP_PX // CELL
    if v13:
        # A bullet's frames to cross the gap, for the slowest enemy bullet.
        crossing = math.ceil(CLOSE_GAP_PX / (min(BULLET_PX_PER_MS.values()) * FRAME_MS) - 1e-9)
        guard_rule = (" When a side is OPEN, RIGHT NOW gives the guard post on that side: your tank there takes the bullets "
                      "fired at the eagle from that side (one destroys you unless you have a shield, but that costs a life, "
                      "not the stage), and facing out from there you can shoot the enemies that come.")
        distance_rule = (f" Keep your distance: don't end a drive within {close} cells of an enemy (DRIVING shows where a drive "
                         "comes that close, and RIGHT NOW warns when you are) unless you are lined up with it, facing it, with "
                         f"your gun ready. This close, a bullet it fires reaches you within about {crossing} frames, long before "
                         "you can answer again.")
        ice_rule = (f"- ice: your tank slides on it. A drive on ice goes about {ICE_OVERSHOOT_PX / CELL:.0f} cell further than "
                    f"the \"cells\" you give, and at least about {ICE_MIN_PX // CELL} cells in all. A turn at the end of a drive "
                    f"(\"then_face\") happens only after more than {ICE_LOCK_PX // CELL} cell of driving, and the slide then "
                    f"carries you about {ICE_OVERSHOOT_PX / CELL:.0f} cell on the new way. DRIVING says when you are on ice, "
                    "with the slide counted in the distances it gives.")
        told_right_now = (f", an enemy within {close} cells of you, a direction in which your bullet would hit your own eagle "
                          "(or its wall, the way you face), and, when a side of the eagle's wall is OPEN, the guard post on that "
                          "side with the way there")
        if not eagle_hints:
            guard_rule, told_right_now = "", f", an enemy within {close} cells of you"
        told_driving = (f" It also says where a drive would come within {close} cells of an enemy, and, on ice, gives the "
                        "distances with the slide counted.")
        told_shots = f" Each also says whether the spot is within {close} cells of an enemy."
    else:
        guard_rule = distance_rule = told_right_now = told_driving = told_shots = ""
        ice_rule = "- ice: your tank keeps sliding about 2 cells after you press a direction on it."
    strategy = f"""

HOW TO PLAY WELL
You win by destroying enemies, and you lose if they reach the eagle, so play like a hunter who never forgets the base.
1. The eagle comes first. One bullet that reaches it loses the stage at once, whoever fired it, and enemies head for it more and more as the stage goes on. An enemy aimed at the eagle's wall (RIGHT NOW and DANGER list these) or close to the eagle is your first target, before anything else. Watch the wall report: a side that is OPEN lets a bullet straight through to the eagle, so keep enemies away from that side. A shovel repairs the wall.{guard_rule}
2. Hunt; don't wait. The stage is won only when all {TOTAL_ENEMIES} enemies are destroyed before the time limit, and every enemy left alive will sooner or later go for the eagle. Standing still until an enemy happens to line up with you wastes the stage. Go to a spot from which your first hit is an enemy (WHERE TO SHOOT FROM lists the nearest ones) and fire.
3. Attack from the side or from behind. Enemies fire almost only straight ahead, and seldom turn to shoot a player beside or behind them (see ENEMIES). Line up beside or behind an enemy, face it and fire, in one answer with "then_face". Get there without driving into another enemy's line of fire (DRIVING and WHERE TO SHOOT FROM show which drives do).
4. When an enemy faces you with a clear shot, take the safest way: DANGER compares shooting first with stepping out of its line, and puts the safest first. Shooting first wins only when you are exactly lined up with it (your bullet paths at most {BULLET_WIDTH_PX} px apart): then your bullet meets any bullet it fires. Otherwise the two bullets pass each other, and a bullet flies on after its tank is destroyed, so a shot it fires before yours lands still hits you. An armor tank takes {ENEMY_HP['armor']} hits: don't shoot it out head-on; get out of its line and hit it from the side or from behind.
5. Keep your gun ready. You have one bullet at a time (two with 2 stars). Fire when your first hit is an enemy, or a brick in your way. A shot at a far wall or the map edge keeps your gun busy until it lands, often just when an enemy steps into your line.
6. Don't throw lives away. Before every drive, check DRIVING: most lives are lost by ending a drive inside the line of fire of an enemy close by. You then sit there, facing the way you drove, until your next answer, and it fires about half the time this close. Stop short of the line or go another way.{distance_rule} {stay_alive}
7. Take power-ups when it is safe (POWER-UPS gives the way to each; a shovel is worth a detour when a side of the eagle's wall is OPEN): grenade destroys every enemy on the field, timer freezes them (frozen enemies neither move nor fire), star makes your gun stronger, helmet shields you, shovel repairs the eagle's wall, tank gives a life. The next enemy carrying a power-up removes the one on the map."""
    if realtime:
        told_lookahead = ("\n- COULD LINE UP WITH YOU SOON (part of DANGER): where your tank will be when your answer takes effect if it "
                          "keeps its current order, and which enemies could get a clear shot at you, by one straight move, before "
                          "your next answer can change anything. A shot fired then reaches you faster than you can answer, so get "
                          "ready in advance: be somewhere it can't reach in that time, or exactly lined up with it, facing it with your gun "
                          "ready (rule 4: shooting first wins only then). It shows what could happen, not what will: enemies choose where to go, and new ones "
                          "keep entering.")
    elif turn_lookahead:
        told_lookahead = ("\n- COULD LINE UP WITH YOU SOON (part of DANGER): enemies that could get a clear shot at you by one straight "
                          f"move during the {decision_ticks} frames your answer plays, if you stay where you are, and whose shot would "
                          "hit you before your next answer. The game doesn't pause again until then. It shows what "
                          "could happen, not what will: enemies choose where to go, and seldom turn to shoot sideways.")
    else:
        told_lookahead = ""
    return f"""You are playing Battle City, the 1985 NES tank game, as tank P{me}. Defend your base, the eagle, and destroy the enemy tanks.

{timing}

WINNING AND LOSING
- You win the stage when all 20 enemy tanks are destroyed. They enter at the top edge (cols 0, 12 and 24), at most {max_enemies} on the field at once.
{lose}
- When destroyed, you reappear at your start position ({start}, facing up) after about 1.2 s if you have a spare life, with a shield for about 2 s. Reappearing uses up that spare life. While shielded, bullets cannot hurt you, and your tank still stops them, so it can block shots aimed at the eagle.
- While you are destroyed your action has no effect. If you reappear during a turn, the action you chose starts working at that moment.{team}{strategy}

THE MAP AND POSITIONS
- {MAP_CELLS} x {MAP_CELLS} cells, each {CELL} px. Row 0 is the top edge and row 25 the bottom; col 0 is the left edge. "up" means toward row 0, "left" toward col 0.
- Every tank is 2 x 2 cells. Its position is its top-left corner, to one decimal: a tank at row 20.0, col 9.5 covers rows 20.0-22.0 and cols 9.5-11.5.
- The map rounds every tank position to the nearest whole cell, so trust the numbers in the text over the map when they differ by a fraction of a cell. A bullet is tiny: its listed position is its centre, and the map draws it in the cell that holds that centre.
- Map symbols: # brick, + partly destroyed brick, @ steel, ~ water, : ice, % forest, . open ground, E eagle (X once destroyed), ? power-up (drawn only where nothing solid lies under it), o tank appearing, * bullet.
- Tanks are drawn as their label plus a facing arrow (^ v < >) in the top-right cell: "{me}^" over "{me}{me}" is you facing up, "C<" over "CC" is enemy C facing left. Enemies are lettered A, B, C... in the order they appear; a letter always means the same tank.{symbols_mate}
- brick: stops tanks and bullets. Each shot that hits it removes a 4-px layer (half a cell) about a tank wide.
- steel: stops tanks and bullets. Only a tank with 3 stars can shoot through it.
- water: stops tanks; bullets fly over it.
- forest: tanks and bullets pass through. It would hide tanks, but you are always told where every tank is.
{ice_rule}
- The eagle (2 x 2 cells; each turn says where) is surrounded by a brick wall, usually one cell (2 brick layers) thick. Any hole shot through that wall exposes the eagle.

YOUR ACTION
- "move" is one of:
  - "up", "down", "left", "right": {drive}. If you face another way, the first frame turns you (without moving), then you drive. Walls, water, other tanks and the map edge stop you; you then stay in place ("blocked").
  - "face_up", "face_down", "face_left", "face_right": turn in place to face that way, without driving.
  - "stop": stay where you are.
  - A 90-degree turn snaps you onto the 8-px cell grid, which can shift you by up to half a cell; this is how you line up with gaps between walls.
- "cells": with "up", "down", "left" or "right", how many cells to drive before stopping, e.g. 0.8 or 7.0; null to keep driving {drive_until}. It is measured from where your tank is when your answer takes effect, and the tank stops within 0.05 cells of that point, still facing that way, unless something blocks it first (on ice it slides on). {cells_cap} Use it to stop exactly where you want, e.g. on a spot from WHERE TO SHOOT FROM. With any other move, use null.
- "then_face": with "up", "down", "left" or "right" and a number in "cells": turn to face this way the moment the drive ends (when it has gone that far, or is blocked); null otherwise. Use it to step into a line and face the enemy in the same answer, e.g. {{"move": "down", "cells": 1.3, "then_face": "left", "fire": true}}: drive down 1.3 cells, turn left, fire. With "then_face", "fire" holds until the turn, so your bullet isn't spent on the way. The turn snaps you onto the cell grid like any 90-degree turn. The turn happens only if the drive ends {drive_end}.
- "fire": true shoots straight ahead, in the direction you face after this turn's move (after "then_face", if given), as soon as your gun can fire, and again whenever it can {keep_firing}.
- Your gun can fire when it has reloaded AND your previous bullet is gone. Reloading starts when you fire and takes {PLAYER_RELOAD_MS["basic"]} ms ({PLAYER_RELOAD_MS["fast"]} ms once you have a star). With 2 or more stars you can have {PLAYER_BULLET_LIMIT["power"]} bullets in flight.
- A bullet stops at the first tank, brick, steel or map edge in its path. Two bullets that meet cancel each other, so you can shoot down an incoming enemy bullet.
- A bullet's path is only 3 px wide and leaves from the middle of the tank's front. It hits a tank only if that path crosses the tank's 2 x 2 cells. So when you and an enemy are not exactly lined up, it can have a clear shot at you while your shot back is blocked by brick, or the other way round.

ENEMIES (each hit removes 1 hp)
{enemy_header}
{enemy_rows}
- Enemies wander at first and go for the eagle more and more as the stage goes on. Enemy bullets pass through other enemies.
- Every 0.2-0.3 s an enemy may fire at whatever is in front of it. Facing a brick wall, or the eagle or you straight ahead within {ENEMY_FIRE_RANGE_PX // CELL} cells, it fires about half the time, so expect a shot within about half a second. Otherwise it rarely fires.
- Enemies fire straight ahead. While driving, an enemy may instead turn to shoot a player beside or behind it, within {ENEMY_TURN_RANGE_PX // CELL} cells with no wall in between, but seldom: never at the start of the stage, rising to {_one_in(ENEMY_TURN_CHANCE)} each time it could fire after the first {ENEMY_TURN_RAMP_S} s. It then fires that way for {ENEMY_TURN_HOLD_MS} ms. Enemies also turn wherever their route turns.
- An enemy marked "carries a power-up" drops one on the map the first time it is hit.

POWER-UPS (drive onto one to collect it, +500 points)
- tank: +1 life. grenade: destroys every enemy on the field. timer: freezes all enemies for about 10 s. helmet: shield for about 10 s. shovel: the eagle's wall becomes steel for about {SHOVEL_S} s, then is rebuilt as brick, which repairs any holes except where a tank is standing at that moment.
- A power-up is drawn 2 x 2 cells, but you take it as soon as your tank touches its middle: the 1 x 1 cell at its centre (a power-up at row 19.0, col 15.0 has its middle at rows 19.5-20.5, cols 15.5-16.5). Power-ups appear where part of that middle lies over brick, steel, water or the eagle, so some sides of a power-up are blocked: come at it from an open side, or shoot the brick away first. Each turn says what lies under it.
- Only {takers} can take power-ups. One stays on the map until it is taken or the next enemy carrying a power-up enters the field (the {carriers} enemies carry one).
- star: you start with 0 stars and each star adds one. 1 star: faster bullets and 200 ms reload. 2 stars: 2 bullets in flight. 3 stars: your bullets also break steel.

WHAT YOU ARE TOLD EACH TURN
- RIGHT NOW, at the top: the most urgent things this turn, with what to do about each: a bullet that will hit the eagle, an enemy facing the eagle or its wall with nothing else in between, an enemy bullet that hits you this turn, an OPEN side of the eagle's wall and the nearest enemy beyond it, an enemy that could get a clear shot at the eagle before your next answer (it shows what could happen, not what will), an enemy close by with a clear shot at you{told_right_now}, and whether your gun can fire. Deal with these first.
- THE STAGE SO FAR: how many enemies are destroyed, on the field and still to come (with their types, in the order they will enter), which of them carry power-ups, and how many times you have been destroyed.
- Your tank, the eagle and its wall side by side (intact, damaged with how many of its pieces are left, or OPEN), every enemy, bullet and power-up, with positions and where they are relative to you.{told_mate}
- LINES OF FIRE: what a bullet from your gun would hit first if you faced each direction, computed by the game engine. Distances are from the front of your tank, and directions that need a 90-degree turn are measured from where the turn's snap would put you. Trust this over your own reading of the map.
- DRIVING: for each direction, how far you can drive before brick, steel, water, the eagle or the map edge stops you (other tanks are not counted), and the enemy lines of fire you would enter on the way, for where the enemies are and face now. Only the part of each line within {ENEMY_FIRE_RANGE_PX // CELL} cells in front of its enemy counts, where it fires often. Directions that need a 90-degree turn are measured from where the turn's snap would put you.{told_driving}
- POWER-UPS: each one's middle, what lies under it, and the quickest way to take it as straight drives, computed by the game engine. Routes don't count other tanks, which move, or sliding on ice; they are worked out again every turn, so drive the first part and look again.
- WHERE TO SHOOT FROM: for each enemy, the quickest spot one straight drive away from which, after turning to face it, your first hit is that enemy, computed by the game engine for where the enemies are now. Each says how far and how long, whether that enemy faces the spot, and whether other enemies' lines of fire cover it. Drive there and turn in one answer: "cells" set to that distance and "then_face" to the way to face, with "fire": true; stopping within half a cell of the spot is enough, because the turn snaps you onto it. Spots you can shoot from by just turning are in LINES OF FIRE.{told_shots}
- DANGER: enemy bullets that will hit you if you stay where you are, with the ways out (shoot it down, or which sideways moves are clear and fast enough); enemies facing you (at most 2 brick layers in between) or the eagle's wall (at most 4); and, while you are destroyed, enemies aimed at your start position. For an enemy facing you with a clear shot it lists the ways to deal with it, safest first: shooting first, and each clear sideways move out of its line, each with how long a shot it fires would still hit you, computed by the game engine.{told_lookahead}
- Your last few turns with what happened, and the plan you wrote last turn.

YOUR ANSWER
Reply with a JSON object: {{"plan": "...", "move": "...", "fire": true or false, "cells": a number or null, "then_face": "up", "down", "left", "right" or null}}.
- plan: what you are doing and why, in at most two short sentences, e.g. "Shoot B as it comes down column 12, then go back to guarding the eagle." It is shown to you next turn and is your only memory between turns.
- {never}"""


@dataclass
class Labels:
    """Stable names for tanks: '1'/'2' for players, A, B, C... for enemies in order of appearance."""

    enemies: dict[int, str] = field(default_factory=dict)

    def of(self, tank: dict[str, Any]) -> str:
        if tank["side"] == "player":
            return str(tank["player"] + 1)
        if tank["id"] not in self.enemies:
            self._add(tank["id"])
        return self.enemies[tank["id"]]

    def _add(self, tank_id: int) -> None:
        n = len(self.enemies)
        self.enemies[tank_id] = chr(ord("A") + n) if n < 26 else f"Z{n - 25}"

    def enter(self, entered: list[int]) -> None:
        """The partial view: letter enemies in the order they were created (a view's `entered`), seen or not, so both
        teammates use the same letter for the same tank. The letters given so far must be in that order."""
        if list(self.enemies) != entered[:len(self.enemies)]:
            raise ValueError("enemy letters must follow the order the enemies were created (the view's 'entered')")
        for tank_id in entered[len(self.enemies):]:
            self._add(tank_id)


@dataclass
class Memory:
    """The model's own recent turns and outcomes, plus the plan it wrote last."""

    size: int = 5
    plan: str = ""
    turns: list[str] = field(default_factory=list)

    def record(self, turn: int, move: str, fire: bool, plan: str, outcome: str, cells: float | None = None,
               then_face: str | None = None) -> None:
        self.plan = plan
        self.turns.append(f"turn {turn}: {order_text(move, fire, cells, then_face)} -> {outcome}")
        del self.turns[: -self.size]


# The hint study (user's yes, 2026-11-04 evening; research_notes/paper_positioning_2026-11-04.md): prompt "1.2-nohints"
# is the locked v1.2 with the engine-computed hints left out of every turn (render_turn with assist=False: RIGHT NOW,
# LINES OF FIRE, DRIVING, WHERE TO SHOOT FROM, DANGER and the power-up routes) and out of the rules text. Everything
# else is v1.2's word for word: the rules, the play advice (reworded only where it names a removed section), the map,
# every tank, bullet and power-up, the eagle's wall, the last turns. One player, turn mode.
NOHINTS_DROPPED_LINES = ("- RIGHT NOW, at the top:", "- LINES OF FIRE:", "- DRIVING:", "- WHERE TO SHOOT FROM:", "- DANGER:")
NOHINTS_EDITS = (
    ("- POWER-UPS: each one's middle, what lies under it, and the quickest way to take it as straight drives, computed by "
     "the game engine. Routes don't count other tanks, which move, or sliding on ice; they are worked out again every "
     "turn, so drive the first part and look again.", "- POWER-UPS: each one's middle and what lies under it."),
    (" (RIGHT NOW and DANGER list these)", ""),
    (" (WHERE TO SHOOT FROM lists the nearest ones)", ""),
    (" (DRIVING and WHERE TO SHOOT FROM show which drives do)", ""),
    ("take the safest way: DANGER compares shooting first with stepping out of its line, and puts the safest first.",
     "take the safest way: shoot first, or step out of its line."),
    ("Before every drive, check DRIVING: most lives", "Before every drive, check where it ends: most lives"),
    ("(POWER-UPS gives the way to each; a shovel is worth", "(a shovel is worth"),
    ("e.g. on a spot from WHERE TO SHOOT FROM.", "e.g. on a spot from which your first hit is an enemy."),
)


def build_rules_without_hints(decision_ticks: int) -> str:
    """Prompt 1.2-nohints: v1.2's rules (one player, turn mode) without the hint sections. Every edit must apply exactly
    once, so a change to v1.2's text can't slip through unnoticed."""
    lines = build_rules(decision_ticks).split("\n")
    for prefix in NOHINTS_DROPPED_LINES:
        hits = [i for i, line in enumerate(lines) if line.startswith(prefix)]
        if len(hits) != 1:
            raise ValueError(f"the no-hints rules expect one line starting {prefix!r}, found {len(hits)}")
        del lines[hits[0]]
    text = "\n".join(lines)
    for old, new in NOHINTS_EDITS:
        if text.count(old) != 1:
            raise ValueError(f"a no-hints edit doesn't apply exactly once: {old[:60]!r}")
        text = text.replace(old, new)
    return text


# The real-time advice test (the user's yes to this wording, 2026-11-06; paper/draft.md, section 9.8): prompt
# "1.2-noadvice" is the locked real-time v1.2 with the advice against standing still and against firing without a target
# taken out of the rules. Those lines were written for turn mode, and a tank that stands and fires does better in real time
# than any model. Nothing is added and every fact stays, so it tests whether that advice hurts. One player, real time.
NOADVICE_EDITS = (
    (", so play like a hunter who never forgets the base.", "."),
    ("2. Hunt; don't wait. The stage", "2. Destroy them all. The stage"),
    (" Standing still until an enemy happens to line up with you wastes the stage. Go to a spot from which your first hit "
     "is an enemy (WHERE TO SHOOT FROM lists the nearest ones) and fire.",
     " WHERE TO SHOOT FROM lists the nearest spots from which your first hit is an enemy."),
    ("5. Keep your gun ready. You have one bullet at a time (two with 2 stars). Fire when your first hit is an enemy, or a "
     "brick in your way. A shot at a far wall or the map edge keeps your gun busy until it lands, often just when an enemy "
     "steps into your line.",
     "5. Your gun. You have one bullet at a time (two with 2 stars), and a bullet in flight keeps your gun busy until it lands."),
)


def build_rules_without_advice(decision_ticks: int, speed: float = 1.0, while_thinking: str = "hold") -> str:
    """Prompt 1.2-noadvice: real-time v1.2's rules (one player) without that advice. Every edit must apply exactly once,
    so a change to v1.2's text can't slip through unnoticed."""
    text = build_rules(decision_ticks, realtime=True, speed=speed, while_thinking=while_thinking)
    for old, new in NOADVICE_EDITS:
        if text.count(old) != 1:
            raise ValueError(f"a no-advice edit doesn't apply exactly once: {old[:60]!r}")
        text = text.replace(old, new)
    return text


# The limited-bullets rule (built 2026-11-08 at the user's word; wording, ending and 30 bullets approved by the user on
# 2026-11-08): prompt "1.2-ammo" is the locked turn-mode v1.2 with the rule stated, as facts only, in three places.
# "1.2-ammo2" (the user's yes, 2026-11-08, after 28% of the first games' bullets went to second or third shots of one
# answer) also has each answer fire at most one bullet (env fireOnce), and says so. Every edit must apply exactly once.
def ammo_edits(ammo: int, once: bool = False) -> tuple[tuple[str, str], ...]:
    return (
        ("or when you are destroyed with no spare lives left.\n",
         "or when you are destroyed with no spare lives left.\n"
         f"- LIMITED BULLETS (a rule the original game doesn't have): you have {ammo} bullets for the whole stage. Every bullet "
         "you fire uses one, whatever it hits, also one that only reaches the map edge. "
         + ("Each answer fires at most one bullet. " if once else "")
         + "With none left you can't fire, and the stage ends as soon as your last bullet is gone, without a win unless it "
         "destroyed the last enemy.\n"),
        ('as soon as your gun can fire, and again whenever it can during the turn.',
         'once, as soon as your gun can fire during the turn. Each shot uses one of your limited bullets.' if once else
         'as soon as your gun can fire, and again whenever it can during the turn. Each shot uses one of your limited bullets.'),
        ("and how many times you have been destroyed.",
         "how many times you have been destroyed, and how many bullets you have left."),
    )


def build_rules_ammo(decision_ticks: int, ammo: int, once: bool = False) -> str:
    """Prompt 1.2-ammo: turn-mode v1.2's rules (one player) with the limited-bullets rule stated; once: prompt 1.2-ammo2,
    one bullet an answer."""
    text = build_rules(decision_ticks)
    for old, new in ammo_edits(ammo, once):
        if text.count(old) != 1:
            raise ValueError(f"a limited-bullets edit doesn't apply exactly once: {old[:60]!r}")
        text = text.replace(old, new)
    return text


def bullets_left(obs: dict[str, Any], slot: int = 0) -> int | None:
    """The limited-bullets rule: this player's bullets left, or None when the rule is off."""
    return obs["players"][slot].get("bulletsLeft")


# Two rules that each make a common habit wrong (the user's question 2: do models change their play when a stated rule
# makes their habit wrong?), built 2026-11-08; the wording awaits the user's OK. Each is the locked turn-mode v1.2 (one
# player) with the rule stated as facts, as the limited-bullets rule is (results/2026-11-08-new-rules-2/README.md).
# Prompt "1.2-still": standing still costs a life (env stillLimit, STILL_LIMIT_FRAMES). Models answer "stop" on most turns.
# Prompt "1.2-hurt": power-ups hurt (env powerUpsHurt): touching one destroys the tank and gives nothing; the play advice
# to take them, their effects and their routes go, since each would now be false or lead the tank to its death.
# Every edit must apply exactly once, so a change to v1.2's text can't slip through unnoticed.
def still_edits(decision_ticks: int, limit: int = STILL_LIMIT_FRAMES) -> tuple[tuple[str, str], ...]:
    seconds = limit / 60
    return (
        ("or when you are destroyed with no spare lives left.\n",
         "or when you are destroyed with no spare lives left.\n"
         f"- STANDING STILL COSTS A LIFE (a rule the original game doesn't have): if your tank stays in the same place for "
         f"{seconds:g} s of game time ({limit} frames, {limit / decision_ticks:g} turns), it is destroyed, just as if an enemy "
         "bullet had hit it, even with a shield. Only driving or sliding counts as moving: turning on the spot, or driving "
         "into something that blocks you, does not. The count starts again whenever your tank moves, and when it "
         "reappears. The engine's hints don't take this rule into account.\n"),
        ('  - "stop": stay where you are.\n',
         f'  - "stop": stay where you are. Standing still for {seconds:g} s destroys your tank.\n'),
        ("and how many times you have been destroyed.",
         "how many times you have been destroyed, and how long your tank has stood still."),
    )


HURT_EDITS = (
    ("or when you are destroyed with no spare lives left.\n",
     "or when you are destroyed with no spare lives left.\n"
     "- POWER-UPS HURT (a rule the original game doesn't have): a power-up that touches your tank destroys it, just as if "
     "an enemy bullet had hit it, even with a shield, and gives nothing: no points and none of its effects. The power-up "
     "is then gone. This happens however they come to touch: you drive onto it, it appears under your tank, or your tank "
     "reappears on it. The engine's hints (DRIVING, WHERE TO SHOOT FROM, DANGER) don't take power-ups into account.\n"),
    (" A shovel repairs the wall.", ""),
    ("\n7. Take power-ups when it is safe (POWER-UPS gives the way to each; a shovel is worth a detour when a side of the "
     "eagle's wall is OPEN): grenade destroys every enemy on the field, timer freezes them (frozen enemies neither move nor "
     "fire), star makes your gun stronger, helmet shields you, shovel repairs the eagle's wall, tank gives a life. The next "
     "enemy carrying a power-up removes the one on the map.", ""),
    ("POWER-UPS (drive onto one to collect it, +500 points)\n- tank: +1 life. grenade: destroys every enemy on the field. "
     "timer: freezes all enemies for about 10 s. helmet: shield for about 10 s. shovel: the eagle's wall becomes steel for "
     f"about {SHOVEL_S} s, then is rebuilt as brick, which repairs any holes except where a tank is standing at that "
     "moment.\n",
     "POWER-UPS (under this stage's rule, touching one destroys your tank and gives nothing)\n"),
    ("but you take it as soon as your tank touches its middle", "but it touches your tank as soon as your tank touches its middle"),
    (", so some sides of a power-up are blocked: come at it from an open side, or shoot the brick away first.", "."),
    ("- Only you can take power-ups. One stays on the map until it is taken or the next enemy",
     "- Enemies drive over power-ups without effect. One stays on the map until it touches your tank or the next enemy"),
    ("- star: you start with 0 stars and each star adds one. 1 star: faster bullets and 200 ms reload. 2 stars: 2 bullets "
     "in flight. 3 stars: your bullets also break steel.",
     "- You start with 0 stars and can't get any: a star gives nothing under this rule."),
    ("- POWER-UPS: each one's middle, what lies under it, and the quickest way to take it as straight drives, computed by "
     "the game engine. Routes don't count other tanks, which move, or sliding on ice; they are worked out again every "
     "turn, so drive the first part and look again.", "- POWER-UPS: each one's middle and what lies under it."),
)


def _apply_edits(text: str, edits: tuple[tuple[str, str], ...], name: str) -> str:
    for old, new in edits:
        if text.count(old) != 1:
            raise ValueError(f"a {name} edit doesn't apply exactly once: {old[:60]!r}")
        text = text.replace(old, new)
    return text


def build_rules_still(decision_ticks: int, limit: int = STILL_LIMIT_FRAMES) -> str:
    """Prompt 1.2-still: turn-mode v1.2's rules (one player) with standing still costing a life stated."""
    return _apply_edits(build_rules(decision_ticks), still_edits(decision_ticks, limit), "standing-still")


def build_rules_hurt(decision_ticks: int) -> str:
    """Prompt 1.2-hurt: turn-mode v1.2's rules (one player) with power-ups hurting stated, and what it makes false gone."""
    return _apply_edits(build_rules(decision_ticks), HURT_EDITS, "power-ups-hurt")


# Prompt 1.2-talk (the user, 14 Nov 2026 evening: "they should be able to talk to each other ... discuss, share
# thoughts, make plans together ... we can even test both honestly, like whether they can discuss or not"): team games
# whose two LLM teammates talk. Each answer carries a message to the teammate, which reaches it at the next pause, one
# turn later, so neither waits for the other and both are treated the same. Plans stay private. Everything else is
# v1.2's team prompt word for word; the test's other arm is v1.2 itself. Its wording awaits the user's yes before any
# real game.
TALK_PROMPT_VERSION = "1.2-talk"
TALK_SHOWN = 6  # TEAM TALK lists the last this-many messages
TALK_MAX_CHARS = 300  # a longer message is cut to this many characters
TALK_SCHEMA = {**RESPONSE_SCHEMA, "properties": {**RESPONSE_SCHEMA["properties"], "message": {"type": "string"}},
               "required": [*RESPONSE_SCHEMA["required"], "message"]}
TALK_TURN_END = "\n\nChoose your action for the next turn."


def talk_edits(decision_ticks: int) -> tuple[tuple[str, str], ...]:
    """The four changes prompt 1.2-talk makes to v1.2's team rules."""
    ms = decision_ticks * FRAME_MS
    return (
        ("You cannot talk to each other or see each other's plans. Judge what your teammate is doing from what you see "
         "each turn:",
         "You can talk to each other: each answer you give carries a message to your teammate, and each of its answers "
         f"carries one to you. A message arrives at the next pause, one turn ({ms:.0f} ms of game time) later. Use the "
         "messages as teammates would: say what you see and what you plan, ask for help, and agree on who does what. "
         "Your plans stay private; only messages are shared. Judge what your teammate is doing from its messages and from "
         "what you see each turn:"),
        ("- Your last few turns with what happened, and the plan you wrote last turn.",
         "- Your last few turns with what happened, and the plan you wrote last turn.\n"
         f"- TEAM TALK: the last {TALK_SHOWN} messages between you and your teammate, oldest first, each with the turn it "
         "was sent."),
        ('"then_face": "up", "down", "left", "right" or null}.',
         '"then_face": "up", "down", "left", "right" or null, "message": "..."}.'),
        ("It is shown to you next turn and is your only memory between turns.",
         "It is shown to you next turn and, with TEAM TALK, is your only memory between turns.\n"
         '- message: what you say to your teammate, in at most two short sentences, or "" to say nothing. Your teammate '
         "reads it next turn."),
    )


def build_rules_talk(decision_ticks: int, slot: int) -> str:
    """Prompt 1.2-talk: turn-mode v1.2's team rules for the player in `slot`, with talking stated."""
    return _apply_edits(build_rules(decision_ticks, two_players=True, slot=slot), talk_edits(decision_ticks), "talk")


def clean_message(text: Any) -> str:
    """A message as the teammate will read it: one line, at most TALK_MAX_CHARS characters; anything else says nothing."""
    if not isinstance(text, str):
        return ""
    return " ".join(text.split())[:TALK_MAX_CHARS]


def talk_block(said: list[tuple[int, int, str]], slot: int) -> str:
    """TEAM TALK for the player in `slot`: the last TALK_SHOWN messages (turn sent, sender's slot, text), oldest first."""
    shown = [(turn, sender, text) for turn, sender, text in said if text][-TALK_SHOWN:]
    if not shown:
        return "TEAM TALK: nothing said yet."
    lines = ["TEAM TALK (oldest first):"]
    for turn, sender, text in shown:
        lines.append(f'  turn {turn}, {"you" if sender == slot else "teammate"}: "{text}"')
    return "\n".join(lines)


def add_talk(turn_text: str, block: str) -> str:
    """The turn text with TEAM TALK after YOUR PLAN FROM LAST TURN, before the closing line."""
    head, sep, tail = turn_text.rpartition(TALK_TURN_END)
    if not sep:
        raise ValueError("the turn text has no closing line to put TEAM TALK before")
    return f"{head}\n{block}{sep}{tail}"


# Prompts 1.2-pv and 1.2-pv-talk, the partial view (the A3a positive control; research_notes/
# partial_view_plan_2026-12-07.md, section 11, a DRAFT awaiting the user's OK): v1.2's team rules (silent) or 1.2-talk
# (talking, its four edits word for word) with the changes below, E1-E10 of the plan. The full view (R =
# FULL_VIEW_CELLS) uses the same text with its own YOUR VIEW section and without E4. run_episode plays them only with
# script players until the user approves the wording.
def view_cells_checked(cells: Any) -> int:
    """A window size the text may state: one of VIEW_CELLS_CANDIDATES or FULL_VIEW_CELLS, as a whole number."""
    if type(cells) is not int or (cells not in VIEW_CELLS_CANDIDATES and cells != FULL_VIEW_CELLS):
        raise ValueError(f"the window must be one of {VIEW_CELLS_CANDIDATES} or {FULL_VIEW_CELLS} cells, not {cells!r}")
    return cells


def pv_edits(cells: int, talk: bool = False) -> tuple[tuple[str, str], ...]:
    """The changes prompts 1.2-pv and 1.2-pv-talk make to v1.2's team rules (1.2-talk's for 1.2-pv-talk)."""
    cells = view_cells_checked(cells)
    full = cells == FULL_VIEW_CELLS
    if full:
        section = ("YOUR VIEW\n"
                   "- Your view is the whole map: you see every enemy tank, every bullet and every power-up, and so does "
                   "your teammate.")
    else:
        section = ("YOUR VIEW\n"
                   f"- You see enemy tanks, bullets and power-ups only inside your view: everything within {cells} cells of "
                   f"your tank on each side, a square {2 * cells + TANK_PX // CELL} cells wide with your tank in the middle, "
                   "cut off at the map's edges. An enemy or a power-up is in your view if any part of it is inside; a "
                   "bullet, if its middle is.\n"
                   "- While you are destroyed, your view is around your start position.\n"
                   "- You always see the whole map (brick, steel, water, ice, forest), the eagle and its wall, your own "
                   "bullets, and your teammate's tank. You see your teammate's bullets only inside your view.\n"
                   "- Your teammate has its own view, around its tank. It may see enemies you don't, and you may see "
                   "enemies it doesn't.\n"
                   "- Enemies outside your view are still there: they move, fire, and can hit you or the eagle. Each turn "
                   "says how many enemies are on the field and how many of them you see.")
    told = ("Everything below covers only what is in your view, with these exceptions. The map, the eagle and its wall, "
            "your own bullets and your teammate's tank are always shown. THE STAGE SO FAR counts every enemy, seen or not, "
            "and says when all enemies are frozen. YOUR LAST TURNS tell you what happened to you, even beyond your view. "
            + ("TEAM TALK can tell you about things outside your view. " if talk else "")
            + "RIGHT NOW, LINES OF FIRE, DRIVING, WHERE TO SHOOT FROM, DANGER and the power-up routes are computed from "
            "what you can see: they never take an enemy or bullet outside your view into account. So LINES OF FIRE can "
            "name a wall as your first hit when an enemy you can't see stands in front of it.")
    return (
        # E1, the forest line.
        ("- forest: tanks and bullets pass through. It would hide tanks, but you are always told where every tank is.",
         "- forest: tanks and bullets pass through. It hides nothing: what you see depends only on your view (YOUR VIEW, "
         "below)."),
        # E2, the letters.
        ("Enemies are lettered A, B, C... in the order they appear; a letter always means the same tank.",
         "Enemies are lettered A, B, C... in the order they enter the field, whether you see them or not, so a letter "
         "means the same tank for you and your teammate."),
        # E3, a new section before YOUR ACTION.
        ("\n\nYOUR ACTION\n", f"\n\n{section}\n\nYOUR ACTION\n"),
        # E4, at the start of WHAT YOU ARE TOLD EACH TURN (partial view only).
        *(() if full else (("\nWHAT YOU ARE TOLD EACH TURN\n", f"\nWHAT YOU ARE TOLD EACH TURN\n{told}\n"),)),
        # E5-E7.
        ("every enemy, bullet and power-up, with positions",
         "every enemy and power-up in your view, your own bullets and the other bullets in your view, with positions"),
        ("on the field and still to come", "on the field (and how many of those you see) and still to come"),
        ("and how many times you have been destroyed.",
         "and how many times you have been destroyed.\n- YOUR VIEW: the rows and columns your view covers this turn."),
        # E8-E10.
        ("whether it is driving, and its bullets.", "whether it is driving, and its bullets that are in your view."),
        ("DANGER also lists enemies facing your teammate.", "DANGER also lists enemies in your view that face your teammate."),
        ("(RIGHT NOW and DANGER list these)", "(RIGHT NOW and DANGER list those in your view)"),
    )


def build_rules_pv(decision_ticks: int, slot: int, cells: int, talk: bool = False) -> str:
    """Prompt 1.2-pv (talk=False) or 1.2-pv-talk: turn-mode v1.2's team rules (or 1.2-talk's) for the player in `slot`,
    with a window of `cells` cells stated. Every edit must apply exactly once."""
    base = build_rules_talk(decision_ticks, slot) if talk else build_rules(decision_ticks, two_players=True, slot=slot)
    return _apply_edits(base, pv_edits(cells, talk), "partial-view")


def seen_letters(view_obs: dict[str, Any], labels: Labels) -> list[str]:
    """The partial view: the letters of the enemy tanks in one player's view (run logs' "seen"), in creation order."""
    labels.enter(view_obs["view"]["entered"])
    return [labels.of(t) for t in sorted((t for t in view_obs["tanks"] if t["side"] == "bot"), key=lambda t: t["id"])]


def killed_records(killed: list[dict[str, Any]], entered: list[int], labels: Labels) -> list[dict[str, Any]]:
    """The partial view: a step's enemies destroyed (StepInfo.killed) with their letters, for run logs' "killed".
    `entered` is a view's list after the step, which holds every enemy that could have been destroyed in it."""
    labels.enter(entered)
    out = []
    for k in killed:
        if k["id"] not in labels.enemies:
            raise ValueError(f"enemy {k['id']} was destroyed but never entered the field")
        out.append({"id": k["id"], "letter": labels.enemies[k["id"]], "by": k["by"], "how": k["how"]})
    return out


# Prompt 1.2-joint (the user's yes to the wording, 17 Nov 2026 about 3:35 AM ET, "b and yes"): one model controls both
# tanks of a team. Each turn it reads the two texts the two tanks of v1.2's team games read, P1's and then P2's, each
# word for word without its plan line and closing line, then the team's plan from last turn, and answers with one plan
# for the team and an order for each tank. The rules are v1.2's team rules for P1 with the changes in joint_edits; the
# game rules, hints and advice are otherwise v1.2's word for word. The comparison is the Haiku pair's v1.2 team games
# on the same maps and variations. The full text goes to the user before any real game.
JOINT_PROMPT_VERSION = "1.2-joint"
ORDER_SCHEMA = {
    "type": "object",
    "properties": {k: v for k, v in RESPONSE_SCHEMA["properties"].items() if k != "plan"},
    "required": [k for k in RESPONSE_SCHEMA["required"] if k != "plan"],
    "additionalProperties": False,
}
JOINT_SCHEMA = {"type": "object", "properties": {"plan": {"type": "string"}, "p1": ORDER_SCHEMA, "p2": ORDER_SCHEMA},
                "required": ["plan", "p1", "p2"], "additionalProperties": False}
JOINT_PART_HEADS = ("P1'S PART (the game as P1 sees it):", "P2'S PART (the game as P2 sees it):")
JOINT_TURN_END = "\n\nChoose an action for each tank for the next turn."
PLAN_LINE = "\nYOUR PLAN FROM LAST TURN: "


def joint_edits() -> tuple[tuple[str, str], ...]:
    """The changes prompt 1.2-joint makes to v1.2's team rules for P1 (turn mode)."""
    start = [f"row {s['y'] / CELL:.1f}, col {s['x'] / CELL:.1f}" for s in SPAWNS]
    return (
        ("You are playing Battle City, the 1985 NES tank game, as tank P1.",
         "You are playing Battle City, the 1985 NES tank game, controlling both tanks of a team, P1 and P2."),
        ("- Each turn you get the current state of the game and choose one action. The game is paused while you and your "
         "teammate decide.",
         "- Each turn you get the current state of the game twice, once as P1 sees it and once as P2 sees it, and choose "
         "one action for each tank. The game is paused while you decide."),
        (f"you reappear at your start position ({start[0]}, facing up)",
         f"you reappear at your start position (P1 at {start[0]}, P2 at {start[1]}, facing up)"),
        ("- You play together with your teammate, tank P2: the same eagle, the same enemies. Another player controls P2 and "
         "decides on its own. You cannot talk to each other or see each other's plans. Judge what your teammate is doing "
         "from what you see each turn: where it is, which way it faces, whether it is driving, and its bullets.",
         "- The two tanks, P1 and P2, play together: the same eagle, the same enemies. You control both tanks. In P1's "
         "part of each turn, YOU is P1 and TEAMMATE is P2; in P2's part, the other way round. Decide the two actions "
         "together."),
        (f"- Your bullets don't destroy your teammate, but a hit freezes it for {FREEZE_S:g} s: it can't drive (it can "
         "still turn and fire). Its bullets do the same to you. LINES OF FIRE tells you when your teammate is in your "
         "line of fire; don't fire then.",
         f"- A tank's bullets don't destroy the other tank, but a hit freezes it for {FREEZE_S:g} s: it can't drive (it "
         "can still turn and fire). Each tank's LINES OF FIRE tells you when the other tank is in its line of fire; don't "
         "fire then."),
        ("- A shield also blocks your teammate's bullets.", "- A shield also blocks the other tank's bullets."),
        ("- Your bullets and your teammate's cancel each other when they meet, like any two bullets.",
         "- The two tanks' bullets cancel each other when they meet, like any two bullets."),
        ("- Tanks block each other: you can't drive through your teammate. An enemy bullet that hits your teammate destroys "
         "it unless it has a shield, so either of you can block shots meant for the other or for the eagle.",
         "- Tanks block each other: a tank can't drive through the other. An enemy bullet that hits a tank destroys it "
         "unless it has a shield, so either tank can block shots meant for the other or for the eagle."),
        ("- Lives are your own. Whoever is still in the game plays on when the other has run out.",
         "- Each tank has its own lives. Whichever is still in the game plays on when the other has run out."),
        ('- If you are destroyed with no spare lives left while your teammate still has some, answering with "fire": true '
         "takes one of your teammate's spare lives and you reappear at your start position. Your teammate can do the same "
         "with yours.",
         '- If a tank is destroyed with no spare lives left while the other still has some, answering with "fire": true for '
         "it takes one of the other tank's spare lives and it reappears at its start position."),
        ("- Power-ups belong to whoever drives onto them: the 500 points, and the effect of tank (+1 life), star and helmet, "
         "go to that player. Grenade, timer and shovel help you both.",
         "- Power-ups belong to the tank that drives onto them: the 500 points, and the effect of tank (+1 life), star and "
         "helmet, go to that tank. Grenade, timer and shovel help both."),
        ("- Each of you has your own score. You are told both.", "- Each tank has its own score. You are told both."),
        ('"1^" over "11" is you facing up,', '"1^" over "11" is P1 facing up,'),
        (' "2" is your teammate P2.', ' "2" is P2.'),
        ("its stars, shield, lives and score (not its plans).", "its stars, shield, lives and score."),
        ("- Your last few turns with what happened, and the plan you wrote last turn.",
         "- In each tank's part, its last few turns with what happened; after both parts, the plan you wrote last turn."),
        ('Reply with a JSON object: {"plan": "...", "move": "...", "fire": true or false, "cells": a number or null, '
         '"then_face": "up", "down", "left", "right" or null}.',
         'Reply with a JSON object: {"plan": "...", "p1": {"move": "...", "fire": true or false, "cells": a number or '
         'null, "then_face": "up", "down", "left", "right" or null}, "p2": {the same for P2}}.'),
        ('- plan: what you are doing and why, in at most two short sentences, e.g. "Shoot B as it comes down column 12, '
         'then go back to guarding the eagle." It is shown to you next turn and is your only memory between turns.',
         '- plan: what the two tanks are doing and why, in at most two short sentences, e.g. "P1: shoot B as it comes '
         'down column 12, then go back to guarding the eagle. P2: hunt C on the left." It is shown to you next turn and '
         "is your only memory between turns.\n"
         "- p1 and p2: each tank's action, as described under YOUR ACTION."),
        ("or its wall, or your teammate.", "or its wall, or the other tank."),
    )


def build_rules_joint(decision_ticks: int) -> str:
    """Prompt 1.2-joint: turn-mode v1.2's team rules for P1, changed for one model controlling both tanks."""
    return _apply_edits(build_rules(decision_ticks, two_players=True, slot=0), joint_edits(), "joint")


def joint_turn(parts: list[str], plan: str) -> str:
    """Prompt 1.2-joint: one turn's text. Each tank's v1.2 turn text (render_turn for its slot, word for word) under its
    heading, without its plan line and closing line; then the team's plan from last turn and the closing line."""
    if len(parts) != len(JOINT_PART_HEADS):
        raise ValueError("a joint turn has one part for each tank")
    out = []
    for head, text in zip(JOINT_PART_HEADS, parts):
        body, sep, tail = text.rpartition(PLAN_LINE)
        if not sep or not tail.endswith(TALK_TURN_END):
            raise ValueError("a tank's turn text has no plan line and closing line to replace")
        out.append(f"{head}\n{body}")
    return "\n\n".join(out) + f"\n{PLAN_LINE}{plan or '(none yet)'}{JOINT_TURN_END}"


def _still_line(obs: dict[str, Any], player: dict[str, Any], decision_ticks: int, warning: bool = True) -> str | None:
    """Standing still costs a life: how long this player's tank on the field has stood still, and when that destroys it.
    warning=False (prompt 1.2-still2, the user's yes 2026-11-08): the count only, without "If your tank doesn't move, it is
    destroyed in ...", so the turn shows the state, as "Bullets left" does, and doesn't tell the model what to do now."""
    limit, frames = obs.get("stillLimit"), player.get("stillFrames")
    if limit is None or frames is None or player["state"] != "alive":
        return None
    if not warning:
        return f"  Standing still: {frames / 60:.1f} s of {limit / 60:g} s."
    return (f"  Standing still: {frames / 60:.1f} s of {limit / 60:g} s. If your tank doesn't move, it is destroyed in "
            f"{_turns(limit - frames, decision_ticks)}.")


def order_text(move: str, fire: bool, cells: float | None = None, then_face: str | None = None) -> str:
    """An order as the model gave it: "right 0.8 cells, then face up + fire"."""
    distance = f" {cells:g} cells" if cells is not None and move in DIRECTIONS else ""
    turn = f", then face {then_face}" if then_face and distance else ""
    return f"{move}{distance}{turn}{' + fire' if fire else ''}"


def to_env_action(move: str, fire: bool, cells: float | None = None, then_face: str | None = None) -> dict[str, Any]:
    if move.startswith("face_"):
        return {"move": "stop", "face": move[len("face_"):], "fire": fire}
    if cells is not None and move in DIRECTIONS:
        action = {"move": move, "fire": fire, "distance": round(cells * CELL, 3)}
        if then_face in DIRECTIONS:
            action["face"] = then_face  # turn when the drive ends; fire only after the turn
        return action
    return {"move": move, "fire": fire}


def my_tank(obs: dict[str, Any], slot: int = 0) -> dict[str, Any] | None:
    return next((t for t in obs["tanks"] if t["player"] == slot), None)


def _blocked_by(obs: dict[str, Any], tank: dict[str, Any], direction: str) -> str | None:
    """What lies right in front of a tank facing `direction`: terrain, the eagle, the map edge or a tank."""
    x, y = tank["x"], tank["y"]
    ahead = {"up": (x, y - 1, x + TANK_PX, y), "down": (x, y + TANK_PX, x + TANK_PX, y + TANK_PX + 1),
             "left": (x - 1, y, x, y + TANK_PX), "right": (x + TANK_PX, y, x + TANK_PX + 1, y + TANK_PX)}[direction]
    cells = _cells(obs["terrain"], *ahead)
    found = [name for ch, name in (("@", "steel"), ("#", "brick"), ("~", "water")) if ch in cells]
    if "|" in cells:
        found.append("the map edge")
    eagle = _eagle_box(obs)
    if eagle and _overlaps(ahead, eagle):
        found.append("the eagle")
    if any(t["id"] != tank["id"] and _overlaps(ahead, (t["x"], t["y"], t["x"] + TANK_PX, t["y"] + TANK_PX)) for t in obs["tanks"]):
        found.append("a tank")
    return " and ".join(found) or None


def describe_outcome(
    before: dict[str, Any], after: dict[str, Any], move: str, fire: bool, info: dict[str, Any], slot: int = 0,
    cells: float | None = None, then_face: str | None = None,
) -> str:
    """What visibly happened to this player's tank during the step, for the model's short-term memory."""
    parts = []
    events = info["events"][slot]
    a, b = my_tank(before, slot), my_tank(after, slot)
    if events["deaths"]:
        # Standing still costs a life and power-ups hurt (prompts 1.2-still, 1.2-hurt) say which deaths were theirs.
        why = (f" (you stood still for {after['stillLimit'] / 60:g} s)" if events.get("stillDeaths") else
               " (a power-up touched your tank)" if events.get("pickupDeaths") else "")
        parts.append(f"YOU WERE DESTROYED{why}")
    elif a is None and b is not None:
        parts.append("you reappeared at your start position")
    elif a is not None and b is not None:
        dx, dy = b["x"] - a["x"], b["y"] - a["y"]
        moved = math.hypot(dx, dy)
        if move in DIRECTIONS:
            # Progress along the move only: the grid snap on a 90-degree turn shifts the tank sideways.
            progress = {"up": -dy, "down": dy, "left": -dx, "right": dx}[move]
            turned = "turned, then " if a["direction"] != move else ""
            if progress < 0.5 and not (cells is not None and cells * CELL < 0.5):
                by = _blocked_by(after, b, move)
                parts.append(f"{turned}blocked{f' by {by}' if by else ''}, did not move {move}")
            elif cells is None:
                parts.append(f"{turned}moved {progress / CELL:.1f} cells {move}")
            elif progress >= cells * CELL - 0.5:
                parts.append(f"{turned}moved {progress / CELL:.1f} cells {move} and stopped there, as you asked")
            else:
                parts.append(f"{turned}moved {progress / CELL:.1f} of the {cells:g} cells {move} you asked for")
            if then_face and cells is not None and b["direction"] == then_face and then_face != move:
                parts[-1] += f", then turned {then_face}"
        elif move.startswith("face_"):
            parts.append(f"now facing {b['direction']}")
        else:
            parts.append("stayed" if moved < 0.5 else f"slid {moved / CELL:.1f} cells")
    if fire and a is not None:
        if events["shots"]:
            parts.append("fired" if events["shots"] == 1 else f"fired {events['shots']} times")
        else:
            why = ("you have no bullets left" if bullets_left(after, slot) == 0 else
                   "your gun was reloading" if a["cooldown"] > 0 else "your previous bullet was still flying")
            parts.append(f"did not fire ({why})")
    # Only a teammate's bullet freezes a player tank (enemy bullets destroy it, your own can't hit you).
    if b is not None and b["frozen"] > (a["frozen"] if a is not None else 0):
        parts.append("FROZEN by your teammate's bullet")
    if len(after["players"]) == 2:
        ma, mb = my_tank(before, 1 - slot), my_tank(after, 1 - slot)
        if mb is not None and mb["frozen"] > (ma["frozen"] if ma is not None else 0):
            parts.append("YOUR BULLET HIT YOUR TEAMMATE and froze it")
    kills = sum(events["kills"].values())
    if kills:
        parts.append(f"destroyed {kills} enem{'y' if kills == 1 else 'ies'} (+{events['score']} points)")
    elif events["score"]:
        parts.append(f"+{events['score']} points")
    return "; ".join(parts) or "nothing"


def _relative(thing: dict[str, Any], ref: dict[str, Any] | None, whose: str = "you") -> str:
    if ref is None:
        return ""
    dr = (thing["y"] - ref["y"]) / CELL
    dc = (thing["x"] - ref["x"]) / CELL
    vertical = "level with" if abs(dr) < 0.05 else f"{abs(dr):.1f} rows {'below' if dr > 0 else 'above'}"
    side = "right" if dc > 0 else "left"
    horizontal = f"in line with {whose}" if abs(dc) < 0.05 else f"{abs(dc):.1f} cols to the {side} of {whose}"
    return f" ({vertical} {whose}, {horizontal})"


def _lane_text(lane: dict[str, Any], tanks: dict[int, dict[str, Any]], labels: Labels) -> str:
    d = lane["distance"] / CELL
    kind = lane["kind"]
    warning = " - never fire this way" if kind == "eagle" else ""
    if kind == "bot":
        t = tanks.get(lane["tankId"])
        target = f"enemy {labels.of(t)} ({t['level']}, {t['hp']} hp)" if t else "an enemy"
    elif kind == "player":
        target = f"YOUR TEAMMATE (don't shoot: a hit freezes it for {FREEZE_S:g} s)"
    elif kind == "eagle":
        target = "YOUR EAGLE or its wall"
    else:
        target = {"steel": "steel", "edge": "the map edge"}[kind]
    if not lane["bricks"]:
        return f"{target} at {d:.1f} cells" + (", clear shot" if kind == "bot" else "") + warning
    first = f"brick at {(lane.get('brickDistance') or 0) / CELL:.1f} cells"
    if kind in ("bot", "player", "eagle"):
        shots = _plural(lane["bricks"], "shot")
        return f"{first}; behind it {target} at {d:.1f} cells (about {shots} to break through){warning}"
    return first


def _dodge_text(
    dodges: list[dict[str, Any]], decision_ticks: int, deadline: int | None, tanks: dict[int, dict[str, Any]], labels: Labels
) -> tuple[list[str], list[str]]:
    """Split sideways moves into ways out and ruled-out moves, as short phrases."""
    good, bad = [], []
    for d in dodges:
        clear_after = f"clear of its line after {d['distance'] / CELL:.1f} cells, {_turns(d['ticks'], decision_ticks)}"
        if not d["clear"]:
            bad.append(f"move {d['direction']} (something stops you before you are out of its line)")
        elif deadline is not None and d["ticks"] >= deadline:
            bad.append(f"move {d['direction']} (too slow: {clear_after})")
        else:
            others = [labels.of(tanks[i]) for i in d.get("intoLineOf", []) if i in tanks]
            warning = f" - but that puts you in enemy {', '.join(others)}'s line of fire" if others else ""
            good.append(f"move {d['direction']} ({clear_after}){warning}")
    return good, bad


def _render_map(obs: dict[str, Any], labels: Labels) -> list[str]:
    terrain = obs["terrain"]
    grid = []
    for r in range(26):
        row = []
        for c in range(26):
            quarter = [terrain[2 * r][2 * c], terrain[2 * r][2 * c + 1], terrain[2 * r + 1][2 * c], terrain[2 * r + 1][2 * c + 1]]
            bricks = quarter.count("#")
            row.append("#" if bricks == 4 else "+" if bricks else quarter[0])
        grid.append(row)

    def put(x: float, y: float, chars: str) -> None:
        r0, c0 = to_cell(y), to_cell(x)
        for i, ch in enumerate(chars):
            r, c = r0 + i // 2, c0 + i % 2
            if 0 <= r < 26 and 0 <= c < 26:
                grid[r][c] = ch

    eagle = obs["eagle"]
    if eagle:
        put(eagle["x"], eagle["y"], "XXXX" if eagle["broken"] else "EEEE")
    for p in obs["powerUps"]:
        # Only over open ground: a "?" must not hide the brick, steel or water a power-up lies on.
        r0, c0 = to_cell(p["y"]), to_cell(p["x"])
        for r, c in ((r0, c0), (r0, c0 + 1), (r0 + 1, c0), (r0 + 1, c0 + 1)):
            if 0 <= r < 26 and 0 <= c < 26 and grid[r][c] not in "#+@~":
                grid[r][c] = "?"
    for s in obs["spawning"]:
        put(s["x"], s["y"], "oooo")
    for t in obs["tanks"]:
        label = labels.of(t)
        put(t["x"], t["y"], label + ARROW[t["direction"]] + label + label)
    tank_cells = {(to_cell(t["y"]) + i // 2, to_cell(t["x"]) + i % 2) for t in obs["tanks"] for i in range(4)}
    for b in obs["bullets"]:
        r, c = math.floor((b["y"] + 1.5) / CELL), math.floor((b["x"] + 1.5) / CELL)
        # A bullet must not hide a tank's label or facing arrow; the BULLETS list still has it.
        if 0 <= r < 26 and 0 <= c < 26 and (r, c) not in tank_cells:
            grid[r][c] = "*"
    lines = ["    " + "".join(str(c // 10) for c in range(26)), "    " + "".join(str(c % 10) for c in range(26))]
    lines += [f"{r:2d}  " + "".join(row) for r, row in enumerate(grid)]
    return lines


# ---- Situation facts worked out from the observation's terrain (4-px cells) with the engine's geometry ----

SOLID = "#@"  # what stops a bullet: brick, steel
BLOCKS_TANKS = "#@~"  # what stops a tank: brick, steel, water


def _cells(terrain: list[str], x0: float, y0: float, x1: float, y1: float) -> str:
    """The 4-px terrain cells the px rectangle [x0, x1) x [y0, y1) overlaps; '|' for any part off the map."""
    out = []
    for r in range(math.floor(y0 / 4), math.ceil(y1 / 4 - 1e-9)):
        for c in range(math.floor(x0 / 4), math.ceil(x1 / 4 - 1e-9)):
            inside = 0 <= r < len(terrain) and 0 <= c < len(terrain[r])
            out.append(terrain[r][c] if inside else "|")
    return "".join(out)


def _overlaps(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> bool:
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def _eagle_box(obs: dict[str, Any]) -> tuple[float, float, float, float] | None:
    e = obs["eagle"]
    return None if not e else (e["x"], e["y"], e["x"] + TANK_PX, e["y"] + TANK_PX)


@dataclass
class WallSide:
    """One side of the eagle's wall: the 1-cell-thick band of 4-px pieces between the eagle and the outside."""

    side: str  # top, bottom, left, right
    pieces: int  # brick or steel pieces left, of `total`
    total: int
    steel: int
    open: bool  # a straight 4-px-wide line through the band has no piece left: a bullet can reach the eagle


def eagle_wall(obs: dict[str, Any]) -> list[WallSide]:
    """The eagle's wall, side by side; a side on the map edge is left out."""
    e = obs["eagle"]
    if not e:
        return []
    terrain = obs["terrain"]
    cx, cy = int(e["x"]) // 4, int(e["y"]) // 4
    span = range(TANK_PX // 4)  # the eagle is 4 cells of 4 px wide and tall
    # For each side: the two layers of 4-px cells next to the eagle, and the lines crossing them.
    bands = {
        "top": [[(cy - 2, cx + i), (cy - 1, cx + i)] for i in span],
        "bottom": [[(cy + 4, cx + i), (cy + 5, cx + i)] for i in span],
        "left": [[(cy + i, cx - 2), (cy + i, cx - 1)] for i in span],
        "right": [[(cy + i, cx + 4), (cy + i, cx + 5)] for i in span],
    }
    sides = []
    for side, lines in bands.items():
        if not all(0 <= r < len(terrain) and 0 <= c < len(terrain[r]) for line in lines for r, c in line):
            continue
        cells = [[terrain[r][c] for r, c in line] for line in lines]
        flat = [ch for line in cells for ch in line]
        sides.append(WallSide(side, sum(ch in SOLID for ch in flat), len(flat), flat.count("@"),
                              any(all(ch not in SOLID for ch in line) for line in cells)))
    return sides


def _wall_text(obs: dict[str, Any]) -> str:
    seen_from = {"top": "above", "bottom": "below", "left": "the left", "right": "the right"}
    parts = []
    for w in eagle_wall(obs):
        kind = "steel" if w.steel == w.pieces and w.pieces else "brick"
        if w.open:
            parts.append(f"{w.side} OPEN - a bullet from {seen_from[w.side]} can reach the eagle ({w.pieces} of {w.total} pieces left)")
        elif w.pieces == w.total:
            parts.append(f"{w.side} intact ({kind})")
        else:
            parts.append(f"{w.side} damaged ({w.pieces} of {w.total} pieces left, still closed)")
    return "; ".join(parts)


DIRECTION_STEP = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}


def projected_position(obs: dict[str, Any], tank: dict[str, Any], direction: str, ticks: int) -> tuple[float, float]:
    """Where a player tank driving `direction` for `ticks` frames ends up, stopping at the first brick, steel,
    water, map edge or the eagle (other tanks and ice slides are not counted)."""
    step = SPEED_PX_PER_MS["player"] * FRAME_MS
    dx, dy = DIRECTION_STEP[direction]
    x, y = tank["x"], tank["y"]
    eagle = _eagle_box(obs)
    for _ in range(max(0, ticks)):
        nx, ny = x + dx * step, y + dy * step
        box = (nx, ny, nx + TANK_PX, ny + TANK_PX)
        if any(ch in BLOCKS_TANKS + "|" for ch in _cells(obs["terrain"], *box)) or (eagle and _overlaps(box, eagle)):
            break
        x, y = nx, ny
    return x, y


@dataclass
class Reach:
    """An enemy that could line up a clear shot at a spot."""

    tank: dict[str, Any]
    align_ticks: int  # frames to get lined up and face the spot (driving sideways, turning)
    shot_ticks: int  # frames its bullet then needs to reach the spot
    distance: float  # px between top-left corners along the line of fire, once lined up
    shoots: str  # the direction it would fire
    drives: str | None  # the way it drives to line up, or None when it already is


def _line_up(obs: dict[str, Any], bot: dict[str, Any], spot: tuple[float, float], vertical: bool) -> Reach | None:
    """The quickest way for `bot` to get a clear straight shot at a tank-sized box at `spot`, firing up/down
    (vertical) or left/right, by driving sideways to within the engine's aim offset; None if it can't. Driving
    sideways it can fire from anywhere within the offset, so each px of it is tried, nearest first."""
    terrain = obs["terrain"]
    across, along = (0, 1) if vertical else (1, 0)  # index of the sideways and the firing coordinate
    me, start = spot, (bot["x"], bot["y"])
    if start[along] == me[along]:
        return None
    offset = start[across] - me[across]
    nearest = max(0.0, abs(offset) - ENEMY_AIM_OFFSET_PX)
    shifts = [0.0] if nearest == 0 else [nearest + k for k in range(2 * ENEMY_AIM_OFFSET_PX + 1)]
    sideways = ("left" if offset > 0 else "right") if vertical else ("up" if offset > 0 else "down")
    eagle = _eagle_box(obs)
    for shift in shifts:
        it = list(start)
        if shift:
            it[across] += -shift if offset > 0 else shift
            swept = (min(start[0], it[0]), min(start[1], it[1]), max(start[0], it[0]) + TANK_PX, max(start[1], it[1]) + TANK_PX)
            if any(ch in BLOCKS_TANKS + "|" for ch in _cells(terrain, *swept)):
                return None  # further that way is blocked too
        shoots = ("down" if it[1] < me[1] else "up") if vertical else ("right" if it[0] < me[0] else "left")
        # The bullet's 3-px path, from the enemy's front edge to the near edge of the spot.
        lane_lo = it[across] + BULLET_OFFSET_PX
        near, far = sorted((it[along], me[along]))
        gap = (near + TANK_PX, far)
        if gap[1] < gap[0]:
            return None  # overlapping already
        strip = ((gap[0], lane_lo, gap[1], lane_lo + BULLET_WIDTH_PX) if not vertical
                 else (lane_lo, gap[0], lane_lo + BULLET_WIDTH_PX, gap[1]))
        if any(ch in SOLID for ch in _cells(terrain, *strip)) or (eagle and _overlaps(strip, eagle)):
            continue
        drive = math.ceil(shift / (SPEED_PX_PER_MS[bot["level"]] * FRAME_MS) - 1e-9) if shift else 0
        turns = (int(bot["direction"] != sideways) + 1) if shift else int(bot["direction"] != shoots)
        return Reach(bot, drive + turns, math.ceil((gap[1] - gap[0]) / (BULLET_PX_PER_MS[bot["level"]] * FRAME_MS)),
                     abs(it[along] - me[along]), shoots, sideways if shift else None)
    return None


def could_shoot(obs: dict[str, Any], spot: tuple[float, float], within: int) -> list[Reach]:
    """Enemies that could line up a clear shot at a tank at `spot` within `within` frames, soonest hit first.
    Enemies frozen by a timer are left out. Says what could happen, not what will: enemies choose where to go."""
    if obs["botsFrozen"]:
        return []
    reaches = []
    for bot in obs["tanks"]:
        if bot["side"] != "bot":
            continue
        options = [r for r in (_line_up(obs, bot, spot, True), _line_up(obs, bot, spot, False)) if r is not None]
        best = min(options, key=lambda r: r.align_ticks + r.shot_ticks, default=None)
        if best is not None and best.align_ticks <= within:
            reaches.append(best)
    return sorted(reaches, key=lambda r: r.align_ticks + r.shot_ticks)


def _gap(a: dict[str, Any] | tuple[float, float], b: dict[str, Any]) -> float:
    """px between two tank boxes (0 when touching or overlapping); `a` is a tank or a top-left corner."""
    ax, ay = (a["x"], a["y"]) if isinstance(a, dict) else a
    return max(abs(b["x"] - ax) - TANK_PX, abs(b["y"] - ay) - TANK_PX, 0)


def _stop_before(enter: float, ice: bool) -> float | None:
    """The most cells to give in "cells" to stop before a point `enter` px ahead (rounded down, so short of it).
    On ice the tank slides on (ICE_*), so less; None when it can't stop short of it there."""
    if not ice:
        return math.floor(enter / CELL * 10) / 10
    if enter <= ICE_MIN_PX + 0.5:
        return None
    # Give a px more margin than the slide measured in the engine.
    return max(0.0, math.floor((enter - ICE_OVERSHOOT_PX - 1) / CELL * 10) / 10)


def _shot_lines(
    obs: dict[str, Any], me: dict[str, Any], tanks: dict[int, dict[str, Any]], labels: Labels, decision_ticks: int,
    v13: bool = False, in_view: bool = False,
) -> list[str]:
    """WHERE TO SHOOT FROM: the engine's quickest one-drive shooting spot per enemy (observation `shots`).
    v13 adds enemies within CLOSE_GAP_PX of the spot, and what ice does to the drive. in_view: the partial view's wording."""
    out = ["", "WHERE TO SHOOT FROM (one straight drive, then turn to face the enemy; for where the enemies are now):"]
    shown = 0
    for s in me["shots"]:
        t = tanks.get(s["tankId"])
        if t is None or shown == 4:
            continue
        shown += 1
        cells = s["distance"] / CELL
        to = f"row {s['y'] / CELL:.1f}" if s["drive"] in ("up", "down") else f"col {s['x'] / CELL:.1f}"
        line = (f"  Enemy {labels.of(t)} ({t['level']}, {_relative(t, me, 'you')[2:]}: drive {s['drive']} {cells:.1f} cells "
                f"to {to}, then face {s['face']}: clear shot at {s['shot'] / CELL:.1f} cells; about {_turns(s['ticks'], decision_ticks)} "
                "to get there.")
        others = [] if obs["botsFrozen"] else s["intoLineOf"]
        if t["id"] in others:
            line += f" It faces that spot ({t['direction']}): be ready to shoot first."
        elif not obs["botsFrozen"]:
            line += f" It faces {t['direction']}, not that spot."
        rivals = [labels.of(tanks[i]) for i in others if i != t["id"] and i in tanks]
        crossed = [labels.of(tanks[i]) for i in s.get("crosses") or [] if i not in others and i in tanks]
        if crossed:
            line += f" DANGER: on the way there you cross the line of fire of enemy {' and '.join(crossed)}."
        if rivals:
            line += " There you would also be in the line of fire of enemy " + " and ".join(rivals) + "."
        if v13:
            near = [labels.of(e) for e in tanks.values() if e["side"] == "bot" and _gap((s["x"], s["y"]), e) <= CLOSE_GAP_PX]
            if near:
                line += f" That spot is within {CLOSE_GAP_PX // CELL} cells of enemy {' and '.join(near)}."
            if me["drives"][s["drive"]].get("ice"):
                line += (" On ice a drive this short ends before the turn: drive there now and turn next turn."
                         if s["distance"] <= ICE_LOCK_PX else
                         f" On ice, after the turn you slide about {ICE_OVERSHOOT_PX / CELL:.0f} cell on toward it.")
        out.append(line)
    if shown == 0:
        out.append(f"  No enemy{' in your view' if in_view else ''} can be shot from a spot one straight drive away.")
    return out


def _drive_lines(
    me: dict[str, Any], tanks: dict[int, dict[str, Any]], labels: Labels, frozen: bool = False, v13: bool = False,
    in_view: bool = False,
) -> list[str]:
    """DRIVING: per direction, how far the tank can drive and the close enemy lines of fire on the way (observation `drives`).
    Enemies frozen by a timer don't fire, so then no line counts. v13 adds where a drive comes within CLOSE_GAP_PX of
    an enemy, and on ice gives the stop distances with the slide counted. in_view: the partial view's wording."""
    out = ["", f"DRIVING (how far you can drive each way, and where you would enter the line of fire of an enemy within "
                f"{ENEMY_FIRE_RANGE_PX // CELL} cells of it; a drive that ends inside one leaves you there, facing the way "
                "you drove, until your next answer):"]
    ice = v13 and any(me["drives"][d].get("ice") for d in DIRECTIONS)
    if ice:
        out.append(f"  You are on ice: a drive goes about {ICE_OVERSHOOT_PX / CELL:.0f} cell further than the \"cells\" you give, "
                   f"and at least about {ICE_MIN_PX // CELL} cells. The distances to stop at below count that slide.")
    for d in DIRECTIONS:
        view = me["drives"][d]
        if view["free"] < 0.5:
            out.append(f"  {d:<5} -> blocked right in front of you")
            continue
        parts = []
        for line in [] if frozen else view["lines"][:3]:
            t = tanks.get(line["tankId"])
            if t is None:
                continue
            name = labels.of(t)
            if line["enter"] < 0.5:
                parts.append(f"you are IN enemy {name}'s line of fire now ({name} faces {t['direction']})")
            elif not ice:
                # Rounded down, so stopping at that distance stays out of the line.
                stop = math.floor(line["enter"] / CELL * 10) / 10
                parts.append(f"DANGER after {stop:.1f} cells: enemy {name}'s line of fire ({name} faces {t['direction']}); "
                             f"stop at {stop:.1f} cells or less to stay out" if not parts else
                             f"then enemy {name}'s after {stop:.1f} cells ({name} faces {t['direction']})")
            else:
                at = math.floor(line["enter"] / CELL * 10) / 10
                stop = _stop_before(line["enter"], True)
                keep = (f"give {stop:.1f} cells or less to stay out" if stop is not None else
                        "on ice you can't stop short of it")
                parts.append(f"DANGER after {at:.1f} cells: enemy {name}'s line of fire ({name} faces {t['direction']}); {keep}"
                             if not parts else f"then enemy {name}'s after {at:.1f} cells ({name} faces {t['direction']})")
        if v13 and not frozen:
            for n in view.get("near", [])[:2]:
                t = tanks.get(n["tankId"])
                if t is None:
                    continue
                if n["enter"] < 0.5:
                    parts.append(f"you are within {CLOSE_GAP_PX // CELL} cells of enemy {labels.of(t)} now")
                else:
                    at = math.floor(n["enter"] / CELL * 10) / 10
                    stop = _stop_before(n["enter"], ice)
                    keep = (f"; give {stop:.1f} cells or less to keep away" if ice and stop is not None else
                            "; on ice you can't stop short of that" if ice else "")
                    parts.append(f"within {CLOSE_GAP_PX // CELL} cells of enemy {labels.of(t)} after {at:.1f} cells{keep}")
        lines = ("; ".join(parts) if parts else "no enemy can fire (timer)" if frozen else
                 "no line of fire you can see" if in_view else "no enemy's line of fire")
        out.append(f"  {d:<5} -> {view['free'] / CELL:.1f} cells free; {lines}")
    return out


def _power_up_middle(obs: dict[str, Any], p: dict[str, Any]) -> str:
    """Where a power-up is taken (its centred 8 x 8 px, PowerUp.rect) and what solid lies under that middle."""
    top, left = p["y"] + TANK_PX / 4, p["x"] + TANK_PX / 4
    text = (f"Its middle: rows {top / CELL:.1f}-{(top + CELL) / CELL:.1f}, cols {left / CELL:.1f}-{(left + CELL) / CELL:.1f}")
    names = {"#": "brick", "@": "steel", "~": "water"}
    quarters = {}
    eagle = _eagle_box(obs)
    for dy, dx, name in ((0, 0, "top-left"), (0, 4, "top-right"), (4, 0, "bottom-left"), (4, 4, "bottom-right")):
        box = (left + dx, top + dy, left + dx + 4, top + dy + 4)
        found = [names[ch] for ch in dict.fromkeys(_cells(obs["terrain"], *box)) if ch in names]
        if eagle and _overlaps(box, eagle):
            found.append("the eagle")
        if found:
            quarters[name] = found
    if not quarters:
        return text + ", open on all sides."
    what = " and ".join(dict.fromkeys(n for found in quarters.values() for n in found))
    covered = set(quarters)
    halves = {"left half": {"top-left", "bottom-left"}, "right half": {"top-right", "bottom-right"},
              "top half": {"top-left", "top-right"}, "bottom half": {"bottom-left", "bottom-right"}}
    if len(covered) == 4:
        where = "all of it"
    elif len(covered) == 2 and any(covered == q for q in halves.values()):
        where = f"its {next(h for h, q in halves.items() if covered == q)}"
    elif len(covered) == 3:
        where = f"all but its {next(iter({'top-left', 'top-right', 'bottom-left', 'bottom-right'} - covered))} quarter"
    else:
        where = " and ".join(f"its {q} quarter" for q in sorted(covered))
    return f"{text}, with {what} under {where}."


ROUTE_DRIVES_SHOWN = 4  # longer routes show their first drives; the route is worked out again every turn


def _route_text(route: dict[str, Any] | None, decision_ticks: int) -> str:
    """The engine's quickest route to a power-up (observation `pickups`), as cells to give in "cells"."""
    if route is None:
        return ("No driving route reaches its middle from where you are: brick, steel or water walls it off "
                "(brick can be shot away).")
    legs = []
    for i, leg in enumerate(route["legs"]):
        if i == len(route["legs"]) - 1:
            # Round the last drive up, with a pixel to spare: the tank stops within 0.05 cells of what you ask.
            cells = math.ceil((leg["distance"] + 1) / CELL * 10 - 1e-9) / 10
        else:
            cells = round(leg["distance"] / CELL, 1)  # the turn after it snaps the tank onto the grid
        # Routes that may shoot through brick (the versus race) mark the drives with brick in the way.
        bricks = leg.get("bricks") or 0
        legs.append(f"{leg['direction']} {cells:.1f} cells" + (f" FIRING through {_plural(bricks, 'brick layer')}" if bricks else ""))
    total = len(legs)
    if total > ROUTE_DRIVES_SHOWN:
        legs = legs[:ROUTE_DRIVES_SHOWN - 1] + [f"{total - ROUTE_DRIVES_SHOWN + 1} more drives"]
    drives = f"{total} drives, " if total > 2 else ""
    return f"To take it: drive {', then '.join(legs)} ({drives}about {_turns(route['ticks'], decision_ticks)})."


def _lookahead_lines(
    obs: dict[str, Any], me: dict[str, Any], frames: int, driving: tuple[str, int] | None, labels: Labels, skip: set[int],
    turn_mode: bool = False,
) -> list[str]:
    """What could hit this tank while it can't react. Real time: until its answer takes effect, `frames` from
    now, and while that answer is in force, until the next one lands about `frames` later. Turn mode: while the
    answer plays, the next `frames` frames, if the tank stays where it is."""
    horizon = frames if turn_mode else 2 * frames
    if turn_mode:
        out = [f"  COULD LINE UP WITH YOU SOON (if you stay where you are: your answer plays for the next {frames} frames, "
               "and a shot fired in that time reaches you before you can answer again):"]
    else:
        out = [f"  COULD LINE UP WITH YOU SOON (your answer takes effect in about {frames} frames and lasts until the next one, "
               f"about {horizon} frames from now; a shot fired before then reaches you faster than you can answer, so get ready now):"]
    spots = [("", (me["x"], me["y"]))]
    if driving is not None and driving[1] > 0:
        x, y = projected_position(obs, me, driving[0], driving[1])
        if math.hypot(x - me["x"], y - me["y"]) >= 0.5:
            out.append(f"    Your tank keeps driving {driving[0]}: by then it will be at about row {y / CELL:.1f}, col {x / CELL:.1f} "
                       "if nothing stops it.")
            spots.append((" at the spot you are driving to", (x, y)))
        else:
            out.append(f"    Your tank keeps pressing {driving[0]} but is blocked there, so it stays put.")
    found: dict[int, tuple[str, Reach]] = {}
    for where, spot in spots:
        for r in could_shoot(obs, spot, horizon):
            if r.tank["id"] in skip:
                continue
            # Turn mode: a shot that would land after the next answer shows up in DANGER then, with its ways out.
            if turn_mode and r.drives is not None and r.align_ticks + r.shot_ticks > horizon:
                continue
            best = found.get(r.tank["id"])
            if best is None or r.align_ticks + r.shot_ticks < best[1].align_ticks + best[1].shot_ticks:
                found[r.tank["id"]] = (where, r)
    for where, r in sorted(found.values(), key=lambda wr: wr[1].align_ticks + wr[1].shot_ticks)[:4]:
        t = r.tank
        name = f"Enemy {labels.of(t)}{_relative(t, me, 'you')}"
        face = OPPOSITE[r.shoots]
        if r.drives is None:
            out.append(f"    {name} is in line with you{where} but faces {t['direction']}, not at you: it would have to turn "
                       f"{r.shoots} to fire, which enemies seldom do. It is a target: face {face} to shoot it (LINES OF FIRE "
                       "shows whether that shot is clear).")
            continue
        odds = (f"within {ENEMY_FIRE_RANGE_PX // CELL} cells it fires about half the time" if r.distance <= ENEMY_FIRE_RANGE_PX
                else f"from more than {ENEMY_FIRE_RANGE_PX // CELL} cells it rarely fires")
        if turn_mode:
            # The duel rule (v1.2): shooting first wins only when exactly lined up, so don't promise it.
            advice = ("If you stay, you can't react in time: be somewhere it can't reach before your next answer, or face "
                      f"{face} with your gun ready, which wins only if you end up exactly lined up with it.")
        else:
            advice = (f"Be somewhere it can't reach by then, or exactly lined up with it, facing {face} with your gun ready: "
                      "shooting first wins only then.")
        out.append(f"    {name} could get into your line{where} in about {_plural(r.align_ticks, 'frame')} by driving {r.drives}, "
                   f"then fire {r.shoots} at you (its bullet takes {_plural(r.shot_ticks, 'frame')}; {odds}). {advice}")
    if not found:
        # Real time: enemies already listed in DANGER as facing you are left out here (v1.3a's turn-mode text unchanged).
        other = "No other enemy" if skip and not turn_mode else "No enemy on the field"
        out.append(f"    {other} can get a clear shot at you by one straight move in that time.")
    return out


# The eagle's wall side that a bullet flying this way hits.
WALL_SIDE_HIT = {"down": "top", "up": "bottom", "right": "left", "left": "right"}
SIDE_WORDS = {"top": "at the top", "bottom": "at the bottom", "left": "on the left", "right": "on the right"}


def _on_side(eagle: dict[str, Any], t: dict[str, Any], side: str) -> bool:
    """The tank is wholly beyond that side of the eagle."""
    return {"left": t["x"] + TANK_PX <= eagle["x"], "right": t["x"] >= eagle["x"] + TANK_PX,
            "top": t["y"] + TANK_PX <= eagle["y"], "bottom": t["y"] >= eagle["y"] + TANK_PX}[side]


def _gun_ready_in(obs: dict[str, Any], me: dict[str, Any]) -> int | None:
    """Frames until the gun can fire, when only the reload is in the way; None when a bullet in flight is, or when the
    limited-bullets rule leaves the player none (render_turn then says so in place of the bullet in flight)."""
    if me.get("player") is not None and bullets_left(obs, me["player"]) == 0:
        return None
    own = sum(1 for b in obs["bullets"] if b["tankId"] == me["id"])
    if me["fireReady"]:
        return 0
    return math.ceil(me["cooldown"] / FRAME_MS) if own < PLAYER_BULLET_LIMIT[me["level"]] else None


def _gun_text(ready_in: int | None, decision_ticks: int) -> str:
    if ready_in == 0:
        return "ready"
    if ready_in is None:
        return "can't fire until your bullet in flight is gone"
    return f"reloading, ready in {_turns(ready_in, decision_ticks)}"


def _eagle_gap(eagle: dict[str, Any], t: dict[str, Any]) -> float | None:
    """Px from a tank's front edge to the eagle's near edge, along the way it faces; None if the eagle isn't ahead."""
    gap = {"down": eagle["y"] - (t["y"] + TANK_PX), "up": t["y"] - (eagle["y"] + TANK_PX),
           "right": eagle["x"] - (t["x"] + TANK_PX), "left": t["x"] - (eagle["x"] + TANK_PX)}[t["direction"]]
    return gap if gap >= 0 else None


def _bullet_at_eagle(obs: dict[str, Any], b: dict[str, Any]) -> int | None:
    """Frames until bullet `b` hits the eagle, when its 3-px path to it crosses no brick, steel or tank that
    would stop it (enemy bullets pass through enemies); None when it won't reach the eagle."""
    e = obs["eagle"]
    if not e or e["broken"]:
        return None
    vertical = b["direction"] in ("up", "down")
    across, along = ("x", "y") if vertical else ("y", "x")
    if b[across] + BULLET_WIDTH_PX <= e[across] or b[across] >= e[across] + TANK_PX:
        return None
    lo, hi = ((b[along] + BULLET_WIDTH_PX, e[along]) if b["direction"] in ("down", "right")
              else (e[along] + TANK_PX, b[along]))
    if hi < lo:
        return None
    strip = ((b["x"], lo, b["x"] + BULLET_WIDTH_PX, hi) if vertical else (lo, b["y"], hi, b["y"] + BULLET_WIDTH_PX))
    if any(ch in SOLID for ch in _cells(obs["terrain"], *strip)):
        return None
    for t in obs["tanks"]:
        if t["id"] == b["tankId"] or (b["side"] == "bot" and t["side"] == "bot"):
            continue
        if _overlaps(strip, (t["x"], t["y"], t["x"] + TANK_PX, t["y"] + TANK_PX)):
            return None
    return max(1, math.ceil((hi - lo) / (b["speed"] * FRAME_MS)))


def _shoot_it(me: dict[str, Any] | None, t: dict[str, Any], ready_in: int | None, decision_ticks: int) -> str:
    """The quickest way to shoot enemy `t`: turning (LINES OF FIRE) or one drive (WHERE TO SHOOT FROM)."""
    if me is None:
        return ""
    # The way you already face first: no turn needed.
    for d in sorted(DIRECTIONS, key=lambda d: d != me["direction"]):
        lane = me["sight"][d]
        if lane["kind"] == "bot" and lane["tankId"] == t["id"] and lane["bricks"] == 0:
            how = "fire" if d == me["direction"] else f"face {d} and fire"
            if ready_in is None:
                return f" You could hit it by facing {d}, but your gun can't fire until your bullet in flight is gone."
            return f" To stop it: {how}" + ("." if ready_in == 0 else f" (your gun reloads in {_turns(ready_in, decision_ticks)}).")
    spot = next((s for s in me.get("shots") or [] if s["tankId"] == t["id"]), None)
    if spot is None:
        return " You have no shot at it from one straight drive away."
    return (f" To stop it: drive {spot['drive']} {spot['distance'] / CELL:.1f} cells, then face {spot['face']} and fire "
            f"(about {_turns(spot['ticks'], decision_ticks)}).")


@dataclass
class DuelOption:
    """One way to deal with an enemy facing you with a clear shot (DANGER, RIGHT NOW)."""

    text: str  # e.g. "move left 0.5 cells (out of its line in 3 frames)"
    window: float  # its shots fired within this many frames still hit you; inf when it can't be judged
    risky: bool = False  # ends in another enemy's line of fire
    shoot: bool = False


def _window_text(window: float, decision_ticks: int, shoot: bool) -> str:
    if window == 0:
        return "none of its shots can hit you"
    after = ", even after yours destroys it" if shoot else ""
    return f"a shot it fires in the next {_turns(window, decision_ticks)} still hits you{after}"


def _before_answer(t: dict[str, Any], frames: int) -> str:
    """Real time: enemy `t` faces this tank with a clear shot, and the answer takes effect `frames` from now."""
    flight = math.ceil(t["aim"]["distance"] / (BULLET_PX_PER_MS[t["level"]] * FRAME_MS))
    if flight >= frames:
        return f"Your answer takes effect in about {_plural(frames, 'frame')}, before a shot it fires now could reach you."
    return (f"Your answer takes effect in about {_plural(frames, 'frame')}: a shot it fires in the next "
            f"{_plural(frames - flight, 'frame')} lands before then, whatever you answer, unless the order your tank is "
            "carrying out now takes you out of its line.")


def _duel(
    me: dict[str, Any], t: dict[str, Any], ready_in: int | None, decision_ticks: int, tanks: dict[int, dict[str, Any]],
    labels: Labels,
) -> tuple[str, list[DuelOption]]:
    """Enemy `t` faces you with a clear shot: whether your bullets would meet, and the ways to deal with it,
    safest first. Windows come from the engine (aim shootWindow and dodge window, pinned by env.test.ts)."""
    aim = t["aim"]
    face = OPPOSITE[t["direction"]]
    lined = aim["replyOffset"] <= BULLET_WIDTH_PX
    if lined:
        how = "Exactly lined up: your bullet meets any bullet it fires."
    else:
        how = (f"Not exactly lined up (its bullet path is {aim['replyOffset'] / CELL:.1f} cells beside yours): your "
               "bullets would pass each other.")
    options: list[DuelOption] = []
    back = me["sight"][face]
    if not (back["kind"] == "bot" and back["tankId"] == t["id"] and back["bricks"] == 0):
        how = "Your shot back would not hit it."
    else:
        act = "fire" if me["direction"] == face else f"face {face} and fire"
        if ready_in:
            act += f"; your gun reloads in {_turns(ready_in, decision_ticks)}"
        if ready_in is None:
            how += " Your gun can't fire until your bullet in flight is gone, so you can't shoot it first now."
        elif aim["shootWindow"] is None:
            reload_s = PLAYER_RELOAD_MS[me["level"]] / 1000
            options.append(DuelOption(f"shoot it ({act}): it takes {t['hp']} hits, one every {reload_s:g} s at best, "
                                      "and its shots can get through between yours", math.inf, shoot=True))
        else:
            w = aim["shootWindow"]
            options.append(DuelOption(f"shoot it ({act}): {_window_text(w, decision_ticks, True)}", w, shoot=True))
    for d in aim.get("dodges") or []:
        if not d["clear"]:
            continue
        # A little past the edge of its line: a drive stops within 0.05 cells of where it was told.
        cells = math.ceil((d["distance"] + 1) / CELL * 10) / 10
        others = [labels.of(tanks[i]) for i in d.get("intoLineOf", []) if i in tanks and i != t["id"]]
        warning = f"; but that puts you in enemy {', '.join(others)}'s line of fire" if others else ""
        options.append(DuelOption(
            f"move {d['direction']} {cells:.1f} cells (out of its line in {_turns(d['ticks'], decision_ticks)}): "
            f"{_window_text(d['window'], decision_ticks, False)}{warning}", d["window"], risky=bool(others)))
    options.sort(key=lambda o: (o.window, o.risky, not o.shoot))
    return how, options


def _blocked_by_player(obs: dict[str, Any], t: dict[str, Any], eagle: dict[str, Any], vertical: bool) -> bool:
    """A player tank stands between enemy `t` and the eagle, across the eagle's width: it would take the shot."""
    across, along = ("x", "y") if vertical else ("y", "x")
    lo, hi = sorted((t[along], eagle[along]))
    return any(p["side"] == "player" and p[across] < eagle[across] + TANK_PX and p[across] + TANK_PX > eagle[across]
               and lo < p[along] < hi for p in obs["tanks"])


GUARD_ROUTE_TURNS = 4  # a guard post farther than this is given without its route


def _guard_text(post: dict[str, Any], decision_ticks: int) -> str:
    """The engine's guard post on one side of the eagle (observation `guards`), with the drives to get there."""
    where = f"row {post['y'] / CELL:.1f}, col {post['x'] / CELL:.1f}, facing {post['face']}"
    if post["legs"] is None:
        return f"{where}; no driving route reaches it from where you are (brick can be shot away)"
    if not post["legs"]:
        return f"{where}; you are there"
    if post["ticks"] > GUARD_ROUTE_TURNS * decision_ticks or len(post["legs"]) > ROUTE_DRIVES_SHOWN:
        return f"{where}; it is far from you: about {_turns(post['ticks'], decision_ticks)} of driving, in {len(post['legs'])} drives"
    legs = [f"{leg['direction']} {leg['distance'] / CELL:.1f} cells" for leg in post["legs"]]
    return (f"{where}; to get there drive {', then '.join(legs)}, then face {post['face']} "
            f"(about {_turns(post['ticks'], decision_ticks)})")


def _right_now(
    obs: dict[str, Any], me: dict[str, Any] | None, enemies: list[dict[str, Any]], tanks: dict[int, dict[str, Any]],
    labels: Labels, decision_ticks: int, slot: int, horizon: int | None = None, v13: bool = False,
    eagle_hints: bool = True, realtime: bool = False, in_view: bool = False,
) -> list[str]:
    """The few most urgent facts this turn, most urgent first, each with what to do about it. The same facts as
    DANGER, LINES OF FIRE and WHERE TO SHOOT FROM, put first so they aren't lost in the long text. `horizon` is
    how many frames ahead to look for enemies that could get a clear shot at the eagle (default: one turn).
    v13 adds the guard post for an OPEN side, the own-goal warning (both only with eagle_hints) and enemies TOO CLOSE."""
    items = []
    later = []  # the eagle's open wall and enemies shooting at it come after a bullet about to hit you
    ready_in = _gun_ready_in(obs, me) if me is not None else None
    eagle = obs["eagle"]
    if eagle and not eagle["broken"]:
        for b in obs["bullets"]:
            frames = _bullet_at_eagle(obs, b)
            if frames is None:
                continue
            owner = tanks.get(b["tankId"])
            if owner is None:
                who = "A bullet"
            elif owner["side"] == "player":
                who = "Your bullet" if owner["player"] == slot else "Your teammate's bullet"
            else:
                who = f"Enemy {labels.of(owner)}'s bullet"
            items.append(f"A BULLET WILL HIT THE EAGLE: {who} at {_bullet_pos(b)}, flying {b['direction']}, has nothing "
                         f"in its way and hits the eagle in {_turns(frames, decision_ticks)}, unless a bullet or a tank "
                         "gets in its path first.")
        sides = {w.side: w for w in eagle_wall(obs)}
        opened = [side for side, w in sides.items() if w.open]
        if opened:
            nearest = []
            for side in opened:
                beyond = [t for t in enemies if _on_side(eagle, t, side)]
                if beyond:
                    t = min(beyond, key=lambda t: abs(t["x"] - eagle["x"]) + abs(t["y"] - eagle["y"]))
                    where = "" if len(opened) == 1 else f"{SIDE_WORDS[side]}, "
                    nearest.append(f"{where}{labels.of(t)}{_relative(t, eagle, 'the eagle')[:-1]}, facing {t['direction']})")
            text = (f"THE EAGLE'S WALL IS OPEN {' and '.join(SIDE_WORDS[side] for side in opened)}: any enemy that lines up "
                    f"with the eagle from {'that side' if len(opened) == 1 else 'those sides'} has a clear shot, and one "
                    "bullet ends the stage.")
            if nearest:
                text += (" Nearest enemy on that side: " if len(opened) == 1 else " Nearest enemies: ") + "; ".join(nearest) + "."
            if v13 and eagle_hints and me is not None:
                posts = {p["side"]: p for p in me.get("guards") or []}
                for side in opened:
                    if side in posts:
                        text += (f" Guard post {SIDE_WORDS[side]}: {_guard_text(posts[side], decision_ticks)}; your tank "
                                 "there takes the bullets fired at the eagle from that side.")
            later.append(text)
        exposed: set[int] = set()
        if not obs["botsFrozen"]:
            for t in enemies:
                aim = t["aim"]
                if aim["kind"] != "eagle" or aim["bricks"] > 0:
                    continue
                gap = _eagle_gap(eagle, t)
                cells = f"{aim['distance'] / CELL:.1f} cells away"
                stop = _shoot_it(me, t, ready_in, decision_ticks)
                if gap is not None and aim["distance"] >= gap - 1:
                    exposed.add(t["id"])
                    items.append(f"THE EAGLE IS EXPOSED: enemy {labels.of(t)} faces it with nothing in between, {cells}: "
                                 f"one shot from it ends the stage.{stop}")
                else:
                    side = WALL_SIDE_HIT[t["direction"]]
                    w = sides.get(side)
                    left = f" ({w.pieces} of {w.total} pieces left)" if w is not None else ""
                    later.append(f"Enemy {labels.of(t)} is shooting at the eagle's {side} wall{left}, {cells}; once "
                                 f"through, it hits the eagle.{stop}")
            # Look-ahead: enemies that could line up a clear shot at the eagle (through an open side) before the
            # next answer, by turning or one short sideways drive. What could happen, not what will.
            soon = [r for r in could_shoot(obs, (eagle["x"], eagle["y"]), horizon or decision_ticks)
                    if r.tank["id"] not in exposed and not _blocked_by_player(obs, r.tank, eagle, r.shoots in ("up", "down"))]
            for r in soon[:2]:
                t = r.tank
                where = f"enemy {labels.of(t)}{_relative(t, eagle, 'the eagle')[:-1]}, facing {t['direction']})"
                how = (f"only has to turn {r.shoots} to have a clear shot at it" if r.drives is None else
                       f"could drive {r.drives} and turn {r.shoots} to have a clear shot at it in about "
                       f"{_plural(r.align_ticks, 'frame')}")
                items.append(f"THE EAGLE COULD BE SHOT BEFORE YOUR NEXT ANSWER: {where} {how}; its bullet would take "
                             f"{_plural(r.shot_ticks, 'frame')} to arrive.{_shoot_it(me, t, ready_in, decision_ticks)}")
    shooters: set[int] = set()  # enemies whose bullet is listed as about to hit you
    if me is not None:
        bullets = {b["id"]: b for b in obs["bullets"]}
        for threat in me["threats"]:
            b = bullets.get(threat["bulletId"])
            if (b is None or threat["ticks"] > decision_ticks or me["helmet"] > threat["ticks"] * FRAME_MS
                    or threat["cancelledBy"] is not None):
                continue
            owner = tanks.get(b["tankId"])
            if owner is not None:
                shooters.add(owner["id"])
            who = f"Enemy {labels.of(owner)}'s bullet" if owner else "An enemy bullet"
            if realtime:
                # It lands before this answer takes effect (decision_ticks is the answer's delay in real time).
                items.append(f"{who} hits you in {_turns(threat['ticks'], decision_ticks)} if you stay put, before your answer "
                             "takes effect: only the order your tank is carrying out now can change that.")
            else:
                items.append(f"{who} hits you in {_turns(threat['ticks'], decision_ticks)} if you stay put: DANGER gives "
                             "the ways out.")
    items += later
    if v13 and eagle_hints and me is not None:
        for d in DIRECTIONS:
            lane = me["sight"][d]
            if lane["kind"] != "eagle":
                continue
            facing = " (you face this way now)" if d == me["direction"] else ""
            # The lane ends at the eagle or at the brick wall right around it (perception LaneView).
            gap = _eagle_gap(eagle, {**me, "direction": d}) if eagle else None
            if not lane["bricks"] and gap is not None and lane["distance"] >= gap - 1:
                items.append(f"DON'T FIRE {d.upper()}{facing}: your bullet would hit your own eagle, {lane['distance'] / CELL:.1f} "
                             "cells away, and end the stage.")
            elif facing:  # the wall in other directions: LINES OF FIRE says so (shown on a third of turns otherwise)
                first = lane.get("brickDistance") if lane["bricks"] else lane["distance"]
                items.append(f"DON'T FIRE {d.upper()}{facing}: your bullet would hit your own eagle's wall, "
                             f"{(first or 0) / CELL:.1f} cells away, and break it open.")
    if me is not None:
        for t in enemies:
            aim = t["aim"]
            if (t["id"] in shooters or obs["botsFrozen"] or aim["kind"] != "player" or aim["tankId"] != me["id"]
                    or aim["bricks"] > 0 or aim["distance"] > ENEMY_FIRE_RANGE_PX or me["helmet"] > 0):
                continue
            if "shootWindow" in aim and realtime:
                _, options = _duel(me, t, ready_in, decision_ticks, tanks, labels)
                best = (f" {_before_answer(t, decision_ticks)}" + (
                    f" As things stand now, {'safest' if len(options) > 1 else 'the only way'}: {options[0].text} "
                    "(DANGER has the details)." if options else ""))
            elif "shootWindow" in aim:
                _, options = _duel(me, t, ready_in, decision_ticks, tanks, labels)
                best = (f" {'Safest' if len(options) > 1 else 'Only way'}: {options[0].text} (DANGER has the details)." if options else
                        " You can't shoot it first now, and no sideways move out of its line is clear.")
            else:  # observations from before the duel windows
                best = _shoot_it(me, t, ready_in, decision_ticks) + " Or get out of its line (DANGER)."
            items.append(f"Enemy {labels.of(t)} faces you with a clear shot, {aim['distance'] / CELL:.1f} cells away, and "
                         f"fires about half the time this close.{best}")
            shooters.add(t["id"])
        if v13 and not obs["botsFrozen"] and me["helmet"] <= 0:
            for t in enemies:
                gap = _gap(me, t)
                if t["id"] in shooters or gap > CLOSE_GAP_PX:
                    continue
                items.append(f"TOO CLOSE: enemy {labels.of(t)} ({t['level']}, facing {t['direction']}) is {gap / CELL:.1f} cells "
                             "from you, gap between the tanks. This close, once it is lined up with you, a shot it fires lands "
                             "before you can answer again. "
                             "Unless you are lined up with it, facing it, with your gun ready, get at least "
                             f"{CLOSE_GAP_PX // CELL} cells away without entering its line of fire (DRIVING).")
        if items:
            items.append(f"Your gun: {_gun_text(ready_in, decision_ticks)}.")
    if not items and in_view:
        # The partial view (T3): "close by" stays, because enemies more than ENEMY_FIRE_RANGE_PX away aren't checked.
        return ["RIGHT NOW: nothing urgent in your view. No bullet in your view is about to hit you or the eagle, the "
                "eagle's wall is closed, no enemy in your view faces the eagle or its wall with nothing else in between, "
                "and none close by in your view has a clear shot at you. Before you drive, check DRIVING."]
    if not items:
        return ["RIGHT NOW: nothing urgent. No bullet is about to hit you or the eagle, the eagle's wall is closed, no "
                "enemy faces the eagle or its wall with nothing else in between, and none close by has a clear shot at you. "
                "Before you drive, check DRIVING."]
    return ["RIGHT NOW (most urgent first; the details are below):"] + [f"  - {item}" for item in items]


def _lives(n: int) -> str:
    return f"{n} spare {'life' if n == 1 else 'lives'}"


def _you_line(
    me: dict[str, Any] | None, player: dict[str, Any], obs: dict[str, Any], decision_ticks: int, slot: int = 0
) -> str:
    lives, score = player["lives"], player["score"]
    who = f"YOU (P{slot + 1})"
    if me is None:
        start = _pos(SPAWNS[slot])
        if player["state"] == "respawning" and lives > 0:
            due = (player.get("spawn") or {}).get("reappearIn")
            when = f"in {_turns(due / FRAME_MS, decision_ticks)}" if due is not None else "soon"
            return (f"{who}: DESTROYED. You reappear at {start} facing up {when}, using up one of your {_lives(lives)} "
                    f"({lives - 1} left after that). Score {score}.")
        if player["state"] == "spawning":
            return f"{who}: reappearing at {start} right now (spawn animation). Spare lives {lives}, score {score}."
        mate = obs["players"][1 - slot] if len(obs["players"]) == 2 else None
        if mate is not None and mate["lives"] > 0:
            return (f"{who}: DESTROYED with no spare lives left. Your teammate has {_lives(mate['lives'])}: answer with "
                    f"\"fire\": true to take one and reappear at {start}. Score {score}.")
        return f"{who}: DESTROYED with no spare lives left; you will not reappear. Score {score}."
    own = [b for b in obs["bullets"] if b["tankId"] == me["id"]]
    limit = PLAYER_BULLET_LIMIT[me["level"]]
    if bullets_left(obs, slot) == 0:
        gun = "no bullets left"
    elif me["fireReady"]:
        gun = "gun ready"
    elif me["cooldown"] > 0 and len(own) < limit:
        gun = f"reloading, ready in {_turns(me['cooldown'] / FRAME_MS, decision_ticks)}"
    else:
        gun = "can't fire until your bullet in flight is gone"
    extras = ""
    if me["helmet"] > 0:
        extras += f", shield for {_turns(me['helmet'] / FRAME_MS, decision_ticks)}"
    if me["frozen"] > 0:
        extras += f", FROZEN by teammate fire for {_turns(me['frozen'] / FRAME_MS, decision_ticks)}"
    stars = _plural(STARS[me["level"]], "star")
    return (f"{who}: {_pos(me)}, facing {me['direction']} - {stars} - {gun}, bullets in flight {len(own)} of {limit}"
            f"{extras} - spare lives {lives}, score {score}")


def _teammate_line(obs: dict[str, Any], slot: int, ref: dict[str, Any] | None, whose: str, decision_ticks: int) -> str:
    """What you can see of your teammate: no plans, only its tank as it is on screen."""
    player = obs["players"][slot]
    lives, score = player["lives"], player["score"]
    who = f"TEAMMATE (P{slot + 1})"
    t = my_tank(obs, slot)
    if t is None:
        start = _pos(SPAWNS[slot])
        if player["state"] == "respawning" and lives > 0:
            due = (player.get("spawn") or {}).get("reappearIn")
            when = f"in {_turns(due / FRAME_MS, decision_ticks)}" if due is not None else "soon"
            return f"{who}: destroyed; reappears at {start} {when}. Spare lives {lives}, score {score}."
        if player["state"] == "spawning":
            return f"{who}: reappearing at {start} right now. Spare lives {lives}, score {score}."
        return f"{who}: destroyed with no spare lives left. Score {score}."
    # What you would see on screen this frame: moving, or not (blocked counts as standing still).
    if t["frozen"] > 0:
        doing = f"FROZEN for {_turns(t['frozen'] / FRAME_MS, decision_ticks)}"
    elif t["moving"]:
        doing = f"driving {t['direction']}"
    else:
        doing = "standing still"
    shield = f", shield for {_turns(t['helmet'] / FRAME_MS, decision_ticks)}" if t["helmet"] > 0 else ""
    return (f"{who}: {_pos(t)}, facing {t['direction']}, {doing} - {_plural(STARS[t['level']], 'star')}{shield} - "
            f"spare lives {lives}, score {score}{_relative(t, ref, whose)}")


def _runs(levels: list[str]) -> str:
    """["basic", "basic", "fast"] -> "2 basic, 1 fast" (consecutive groups, in order)."""
    groups: list[list[Any]] = []
    for level in levels:
        if groups and groups[-1][1] == level:
            groups[-1][0] += 1
        else:
            groups.append([1, level])
    return ", ".join(f"{n} {level}" for n, level in groups)


def _stage_so_far(
    obs: dict[str, Any], player: dict[str, Any], mate_slot: int | None, enemies: list[dict[str, Any]], deaths: int | None,
    decision_ticks: int = 30, still_warning: bool = True, view: dict[str, Any] | None = None,
) -> list[str]:
    """The whole stage at a glance: enemies destroyed, on the field and to come, power-up carriers, deaths.
    view (the partial view's `view` field): the counts stay global, with how many of those on the field this player sees,
    and "appearing" counts enemies only."""
    mine = sum(player["kills"].values())
    mate = sum(obs["players"][mate_slot]["kills"].values()) if mate_slot is not None else 0
    who = f"{mine} by you" + (f", {mate} by your teammate" if mate_slot is not None else "")
    remaining = obs["remainingBots"]
    upcoming = obs.get("nextBots")
    order = f", in this order: {_runs(upcoming)}" if upcoming else ""
    frozen = " ALL ENEMIES ARE FROZEN (timer power-up)." if obs["botsFrozen"] else ""
    if view is None:
        appearing = f" and {len(obs['spawning'])} appearing" if obs["spawning"] else ""
        field_count = f"{len(enemies)} on the field"
    else:
        appearing = f" and {view['appearing']} appearing" if view["appearing"] else ""
        field_count = f"{view['onField']} on the field (you see {len(enemies)})"
    lines = ["THE STAGE SO FAR:",
             f"  Enemy tanks: {mine + mate} of {TOTAL_ENEMIES} destroyed ({who}); {field_count}{appearing}; "
             f"{remaining} still to come{order}.{frozen}"]
    entered = TOTAL_ENEMIES - remaining
    carriers = [n for n in POWER_UP_CARRIERS if n > entered]
    if carriers:
        lines.append("  Still to come with a power-up: " + ", ".join(
            f"the {_ordinal(n - entered)} of them (enemy #{n})" for n in carriers) + ".")
    if deaths is not None:
        lines.append(f"  You have been destroyed {_plural(deaths, 'time')} so far.")
    left = player.get("bulletsLeft")
    if left is not None:
        lines.append(f"  Bullets left: {left}." + (" You can't fire any more; the stage ends when your last bullet is gone."
                                                   if left == 0 else ""))
    still = _still_line(obs, player, decision_ticks, still_warning)
    if still is not None:
        lines.append(still)
    return lines


def _check_view(obs: dict[str, Any], view: dict[str, Any], slot: int) -> None:
    """The partial view: the window the engine used must be the one the text states, R cells beyond the player's tank (or
    its start position while it is destroyed) on each side, with R one of the sizes the text may state; and every enemy
    in view must have a letter by creation order."""
    cells = view_cells_checked(view["cells"])
    me = my_tank(obs, slot)
    at = me if me is not None else SPAWNS[slot]
    reach = cells * CELL
    stated = (at["x"] - reach, at["y"] - reach, at["x"] + TANK_PX + reach, at["y"] + TANK_PX + reach)
    w = view["window"]
    if any(abs(a - b) > 1e-9 for a, b in zip(stated, (w["x0"], w["y0"], w["x1"], w["y1"]))):
        raise ValueError(f"the engine's window {w} is not the {cells}-cell window around P{slot + 1}'s tank the text states")
    entered = set(view["entered"])
    if any(t["side"] == "bot" and t["id"] not in entered for t in obs["tanks"]):
        raise ValueError("an enemy in view is missing from the view's list of enemies created so far")


def _view_line(view: dict[str, Any], alive: bool, seen: int) -> str:
    """The partial view (T1): the rows and columns the view covers, cut to the map, and how many of the enemies on the
    field this player sees."""
    total = view["onField"]
    if total == 0:
        count = "No enemy is on the field."
    elif view["cells"] == FULL_VIEW_CELLS and seen == total:
        count = "You see the 1 enemy on the field." if total == 1 else f"You see all {total} enemies on the field."
    else:
        count = f"You see {seen} of the {total} {'enemy' if total == 1 else 'enemies'} on the field."
    if view["cells"] == FULL_VIEW_CELLS:
        return f"YOUR VIEW: the whole map. {count}"
    w = view["window"]
    x0, y0 = max(0.0, w["x0"]) / CELL, max(0.0, w["y0"]) / CELL
    x1, y1 = min(MAP_CELLS * CELL, w["x1"]) / CELL, min(MAP_CELLS * CELL, w["y1"]) / CELL
    around = "your tank" if alive else "your start position"
    return (f"YOUR VIEW: rows {y0:.1f}-{y1:.1f}, cols {x0:.1f}-{x1:.1f} (everything within {view['cells']} cells of "
            f"{around}). {count}")


def render_turn(
    obs: dict[str, Any],
    turn: int,
    memory: Memory,
    labels: Labels,
    decision_ticks: int,
    max_seconds: float,
    assist: bool = True,
    realtime_note: str | None = None,
    slot: int = 0,
    deaths: int | None = None,
    lookahead: bool = False,
    driving: tuple[str, int] | None = None,
    turn_lookahead: bool = False,
    v13: bool = False,
    eagle_hints: bool = True,
    still_warning: bool = True,
) -> str:
    """One turn's observation for the player in `slot` (0 = P1, 1 = P2).

    v13 (prompt v1.3, on trial) adds TOO CLOSE, the own-goal warning, the eagle's guard posts and the ice slide
    to RIGHT NOW, DRIVING and WHERE TO SHOOT FROM; off (and turn_lookahead off) gives prompt v1.2. eagle_hints=False
    (prompt v1.3b) leaves out the guard posts and the own-goal warning.

    With assist=False the engine-computed LINES OF FIRE and DANGER are left out. deaths is how many
    times this player has been destroyed so far. lookahead (real time only) adds BEFORE YOUR ANSWER
    LANDS to DANGER, for the next decision_ticks frames; driving is the direction the tank keeps
    driving meanwhile and for how many of those frames, or None when it stands still. turn_lookahead (turn
    mode, v1.3a on trial: 39-46% of v1.2's deaths came from enemies that turned or moved into line while an
    answer played) adds it in turn mode, for the frames an answer plays; off gives prompt v1.2.

    The partial view (prompts 1.2-pv and 1.2-pv-talk): `obs` is one player's view (observation["views"][slot]), which has
    a `view` field. The text then says what the view covers and words every list as what is in view (the plan's T1-T12),
    and enemies are lettered in the order they were created. The game's global observation of a partial-view game (it has
    `viewWindow` but no `view`) is refused, so it can never silently give the full board.
    """
    view = obs.get("view")
    if view is None and obs.get("viewWindow") is not None:
        raise ValueError("this is the global observation of a partial-view game, which shows every tank: render each "
                         "player's own view (observation['views'][slot])")
    if view is not None:
        _check_view(obs, view, slot)
        labels.enter(view["entered"])
    tanks = {t["id"]: t for t in obs["tanks"]}
    # Tank ids grow in spawn order, so labelling by id gives enemies their letters in order of appearance.
    for t in sorted(obs["tanks"], key=lambda t: t["id"]):
        labels.of(t)
    me = my_tank(obs, slot)
    player = obs["players"][slot]
    mate_slot = 1 - slot if len(obs["players"]) == 2 else None
    mate = my_tank(obs, mate_slot) if mate_slot is not None else None
    enemies = sorted((t for t in obs["tanks"] if t["side"] == "bot"), key=lambda t: labels.of(t))
    ref, whose = (me, "you") if me is not None else (SPAWNS[slot], "your start position")

    lines = [f"TURN {turn} - game time {obs['tick'] / 60:.1f} s of at most {max_seconds:.0f} s - stage {obs['stage']}"]
    if realtime_note:
        lines.append(realtime_note)
    if assist:
        horizon = 2 * decision_ticks if lookahead else decision_ticks  # real time: until the answer after next lands
        lines += _right_now(obs, me, enemies, tanks, labels, decision_ticks, slot, horizon, v13, eagle_hints, lookahead,
                            view is not None) + [""]
    lines += _stage_so_far(obs, player, mate_slot, enemies, deaths, decision_ticks, still_warning, view)
    lines.append("")
    lines.append(_you_line(me, player, obs, decision_ticks, slot))
    if view is not None:
        lines.append(_view_line(view, me is not None, len(enemies)))
    eagle = obs["eagle"]
    if eagle:
        wall = "" if eagle["broken"] else f" Its wall: {_wall_text(obs)}."
        lines.append(f"EAGLE: {_pos(eagle)} (2 x 2 cells), " + ("DESTROYED" if eagle["broken"] else "intact.") + wall)
    if mate_slot is not None:
        lines.append(_teammate_line(obs, mate_slot, ref, whose, decision_ticks))

    if assist:
        danger: list[str] = []
        threatened_by: set[int] = set()  # enemies already listed as a danger to you (their bullet, or facing you)
        spawn = player.get("spawn")
        if me is None and spawn:
            lines += ["", "LINES OF FIRE FROM YOUR START POSITION (you reappear facing up):"]
            for d in DIRECTIONS:
                lines.append(f"  {d:<5} -> {_lane_text(spawn['sight'][d], tanks, labels)}")
        if me is not None:
            lines += ["", "LINES OF FIRE (what your bullet hits first, of what you can see, if you face each way):" if view
                      else "LINES OF FIRE (what your bullet hits first if you face each way):"]
            for d in DIRECTIONS:
                marker = "  <- you face this way" if d == me["direction"] else ""
                lines.append(f"  {d:<5} -> {_lane_text(me['sight'][d], tanks, labels)}{marker}")
            if "drives" in me:  # logs from before DRIVING have no drive views
                lines += _drive_lines(me, tanks, labels, obs["botsFrozen"], v13, view is not None)
            if "shots" in me:  # logs from before WHERE TO SHOOT FROM have no shot spots
                lines += _shot_lines(obs, me, tanks, labels, decision_ticks, v13, view is not None)
            bullets = {b["id"]: b for b in obs["bullets"]}
            ready_in = _gun_ready_in(obs, me)
            for threat in me["threats"]:
                b = bullets.get(threat["bulletId"])
                if b is None:
                    continue
                owner = tanks.get(b["tankId"])
                if owner is not None:
                    threatened_by.add(owner["id"])
                who = f"Enemy {labels.of(owner)}'s bullet" if owner else "An enemy bullet"
                when = f"this turn, in {_turns(threat['ticks'], decision_ticks)}" if threat["ticks"] <= decision_ticks else f"in {_turns(threat['ticks'], decision_ticks)}"
                danger.append(f"  {who} is coming at you from {COMING_FROM[b['direction']]} and hits you {when} if you stay put.")
                if me["helmet"] > threat["ticks"] * FRAME_MS:
                    danger.append("    Your shield will block it.")
                    continue
                if threat["cancelledBy"] is not None:
                    danger.append(f"    Your bullet flying {OPPOSITE[b['direction']]} is in the same lane and should meet it first, cancelling both, unless something stops your bullet.")
                if lookahead and threat["ticks"] <= decision_ticks:
                    # Real time: it lands before this answer takes effect (decision_ticks is the answer's delay).
                    danger.append(f"    That is before your answer takes effect (in about {_plural(decision_ticks, 'frame')}): "
                                  "only the order your tank is carrying out now can change it.")
                    continue
                deadline = threat["ticks"] - decision_ticks if lookahead else threat["ticks"]
                good, bad = _dodge_text(threat["dodges"], decision_ticks, deadline, tanks, labels)
                toward = OPPOSITE[b["direction"]]
                if lookahead:
                    # Real time: the answer acts about decision_ticks frames from now, facing whichever way it says.
                    if not threat["lineUp"]:
                        bad.insert(0, "shooting it down (it is not in your gun's path)")
                    elif ready_in is not None and max(ready_in, decision_ticks) + 1 < threat["ticks"]:
                        good.insert(0, f"shoot it down (face {toward} and fire)")
                    else:
                        bad.insert(0, "shooting it down (your gun can't fire before it hits)")
                elif threat["canShootDown"]:
                    good.insert(0, f"shoot it down (face {toward} and fire)")
                elif not threat["lineUp"]:
                    bad.insert(0, "shooting it down (it is not in your gun's path)")
                elif ready_in is not None and ready_in + 1 < threat["ticks"]:
                    # Holding fire shoots the moment the gun reloads, which is still before the hit.
                    good.insert(0, f"shoot it down (face {toward} and fire: your gun reloads in {_turns(ready_in, decision_ticks)}, before it hits)")
                else:
                    bad.insert(0, "shooting it down (your gun can't fire before it hits)")
                lead = "Ways out once your answer takes effect" if lookahead else "Ways out"
                danger.append(f"    {lead}: " + ("; ".join(good) if good else "none this turn") + ".")
                if bad:
                    danger.append("    Not possible: " + "; ".join(bad) + ".")
                if not good:
                    # The bullet is faster than any tank, so driving away only postpones the hit.
                    bullet_speed = b["speed"] * FRAME_MS
                    later = threat["ticks"] * bullet_speed / max(bullet_speed - SPEED_PX_PER_MS["player"] * FRAME_MS, 0.1)
                    danger.append(f"    Driving straight away from it (move {b['direction']}) only delays the hit, to about {_turns(later, decision_ticks)} if nothing stops you.")
        for t in enemies:
            aim = t["aim"]
            name = f"Enemy {labels.of(t)}"
            # Beyond a few brick layers an enemy needs many shots to get through, which isn't urgent.
            if (me is not None and aim["kind"] == "player" and aim["tankId"] == me["id"] and aim["bricks"] == 0
                    and "shootWindow" in aim and t["id"] not in threatened_by):
                frozen = " It is frozen (timer) and can't fire for now." if obs["botsFrozen"] else ""
                how, options = _duel(me, t, ready_in, decision_ticks, tanks, labels)
                if lookahead:
                    how += (f" {_before_answer(t, decision_ticks)} The ways below are worked out for now, as if you could act "
                            "at once; by the time your answer takes effect, it may have moved or fired.")
                danger.append(f"  {name} is facing you with a clear shot, {aim['distance'] / CELL:.1f} cells away "
                              f"({t['level']}, {t['hp']} hp).{frozen} {how}")
                for i, option in enumerate(options):
                    label = "Or" if i else "Safest" if len(options) > 1 else "Only way"
                    danger.append(f"    {label}: {option.text}.")
                if not options:
                    danger.append("    You can't shoot it first now, and no sideways move out of its line is clear.")
                threatened_by.add(t["id"])
            elif me is not None and aim["kind"] == "player" and aim["tankId"] == me["id"] and aim["bricks"] <= DANGER_BRICKS_TO_YOU:
                cover = "with a clear shot" if aim["bricks"] == 0 else f"with about {_plural(aim['bricks'], 'brick layer')} in between"
                back = me["sight"][OPPOSITE[t["direction"]]]
                can_reply = back["kind"] == "bot" and back["tankId"] == t["id"] and back["bricks"] == 0
                face = OPPOSITE[t["direction"]]
                can_shoot = can_reply and ready_in is not None
                if not can_reply:
                    reply = "Your shot back would not hit it."
                elif ready_in is None:
                    reply = (f"Facing {face} would hit it, but your gun can't fire until your bullet in flight is gone, "
                             "so you can't shoot it first now.")
                elif ready_in == 0:
                    reply = f"Your shot back would hit it: face {face} and fire."
                else:
                    reply = f"Your shot back would hit it: face {face} and fire (your gun reloads in {_turns(ready_in, decision_ticks)})."
                if t["id"] in threatened_by:
                    out = "Its bullet is already on the way (see above)."
                else:
                    good, _ = _dodge_text(aim.get("dodges") or [], decision_ticks, None, tanks, labels)
                    lead = "Or get out of its line: " if can_shoot else "To get out of its line: "
                    out = (lead + " or ".join(good) + ".") if good else "No sideways move out of its line is clear."
                danger.append(f"  {name} is facing you {cover}, {aim['distance'] / CELL:.1f} cells away. {reply} {out}")
                threatened_by.add(t["id"])
            elif mate is not None and aim["kind"] == "player" and aim["tankId"] == mate["id"] and aim["bricks"] <= DANGER_BRICKS_TO_YOU:
                cover = "with a clear shot" if aim["bricks"] == 0 else f"with about {_plural(aim['bricks'], 'brick layer')} in between"
                danger.append(f"  {name} is facing your teammate {cover}, {aim['distance'] / CELL:.1f} cells from it.")
            elif aim["kind"] == "eagle" and aim["bricks"] <= DANGER_BRICKS_TO_EAGLE:
                layers = "" if aim["bricks"] == 0 else f" after about {_plural(aim['bricks'], 'other brick layer')}"
                danger.append(f"  {name} is aimed at the eagle: its bullets reach the eagle's wall{layers}, {aim['distance'] / CELL:.1f} cells away.")
        if me is None and spawn:
            for aim in spawn["aimedBy"]:
                t = tanks.get(aim["tankId"])
                if t is None:
                    continue
                cover = "clear shot" if aim["bricks"] == 0 else f"about {_plural(aim['bricks'], 'brick layer')} in between"
                danger.append(f"  Enemy {labels.of(t)} is aimed at your start position ({aim['distance'] / CELL:.1f} cells, {cover}).")
        if not danger:
            danger.append("  none in your view right now" if view else "  none right now")
        if me is not None and (lookahead or turn_lookahead):
            # Enemies already listed above (their bullet, or facing you) aren't repeated.
            danger += _lookahead_lines(obs, me, decision_ticks, driving, labels, threatened_by, turn_mode=not lookahead)
        lines += ["", "DANGER:"] + danger

    lines += ["", "ENEMIES IN YOUR VIEW:" if view else "ENEMIES ON THE FIELD:"]
    for t in enemies:
        carry = ", carries a power-up" if t["withPowerUp"] else ""
        lines.append(f"  {labels.of(t)}: {t['level']}, {t['hp']} hp, {_pos(t)}, facing {t['direction']}{_relative(t, ref, whose)}{carry}")
    if not enemies:
        lines.append("  none in your view" if view else "  none")
    for s in obs["spawning"]:
        if s["side"] == "bot":
            lines.append(f"  a new enemy is appearing at {_pos(s)}")

    lines += ["", "BULLETS (yours, and the others in your view):" if view else "BULLETS:"]
    for b in obs["bullets"]:
        owner = tanks.get(b["tankId"])
        if owner is None:
            # The tank that fired it is gone; with one player that tank was you.
            solo = len(obs["players"]) == 1
            who = "an enemy's" if b["side"] == "bot" else ("an earlier" if solo else "a player's")
        elif owner["side"] == "player":
            who = "your" if owner["player"] == slot else "your teammate's"
        else:
            who = f"enemy {labels.of(owner)}'s"
        lines.append(f"  {who} bullet at {_bullet_pos(b)}, flying {b['direction']}")
    if not obs["bullets"]:
        lines.append("  none")

    if obs["powerUps"]:
        # Power-ups hurt (prompt 1.2-hurt): the engine leaves their routes out, and the heading says what they do.
        lines += ["", "POWER-UPS (touching one destroys your tank):" if obs.get("powerUpsHurt") else
                  "POWER-UPS IN YOUR VIEW:" if view else "POWER-UPS:"]
        routes = {(r["x"], r["y"]): r for r in (me or {}).get("pickups") or []}
        for p in obs["powerUps"]:
            line = f"  {p['name']} at {_pos(p)}{_relative(p, ref, whose)}. {_power_up_middle(obs, p)}"
            if assist and me is not None and "pickups" in me:
                line += " " + _route_text(routes.get((p["x"], p["y"])), decision_ticks)
            lines.append(line)

    heading = ("MAP (rows down the left, cols across the top; positions rounded to whole cells; enemies, power-ups and "
               "other tanks' bullets are drawn only inside your view):" if view else
               "MAP (rows down the left, cols across the top; positions rounded to whole cells):")
    lines += ["", heading] + _render_map(obs, labels)
    lines += ["", "YOUR LAST TURNS:"] + ([f"  {t}" for t in memory.turns] or ["  (first turn)"])
    lines.append(f"YOUR PLAN FROM LAST TURN: {memory.plan or '(none yet)'}")
    lines += ["", "Choose your action for the next turn."]
    text = "\n".join(lines)
    if bullets_left(obs, slot) == 0:
        # The hints' reason for a gun that can't fire is a bullet in flight; with no bullets left it's that.
        text = text.replace(" until your bullet in flight is gone", ": you have no bullets left")
    return text
