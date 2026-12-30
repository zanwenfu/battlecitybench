"""Versus mode: two AI players, each defending its own eagle and attacking the other's, on a map that is the same
from both sides (env versus.ts). Each player reads its own view of the game (env versus-view.ts): P2's is the game
turned 180 degrees, so both see themselves start at the bottom and read the same kind of text, built by the same
code. In a view, player 0 is the reader ("1" on the map) and player 1 the opponent ("2"). P2's answers are turned
back (up <-> down, left <-> right) before they reach the game.

Every fact stated here comes from the engine: the numbers are the constants of prompt.py (EngineConstantsTest) and
the ones below (VersusConstantsTest), the hints from the views.
"""
from __future__ import annotations

import math
from typing import Any

from .prompt import (
    BULLET_WIDTH_PX,
    CELL,
    COMING_FROM,
    DANGER_BRICKS_TO_EAGLE,
    DANGER_BRICKS_TO_YOU,
    DIRECTIONS,
    ENEMY_FIRE_RANGE_PX,
    FRAME_MS,
    FREEZE_S,
    MAP_CELLS,
    OPPOSITE,
    PLAYER_BULLET_LIMIT,
    PLAYER_BULLET_PX_PER_MS,
    PLAYER_RELOAD_MS,
    ROUTE_DRIVES_SHOWN,
    SPEED_PX_PER_MS,
    STARS,
    TANK_PX,
    Labels,
    Memory,
    _bullet_at_eagle,
    _bullet_pos,
    _cells,
    _gun_ready_in,
    _gun_text,
    _lives,
    _overlaps,
    _plural,
    _pos,
    _relative,
    _render_map,
    _route_text,
    _turns,
    _wall_text,
    cells_per_turn,
    describe_outcome,
    my_tank,
)

# Versus facts (env versus.ts; VersusConstantsTest checks them against the engine).
POWER_UP_PAIR_S = 20  # a pair of power-ups every this many seconds of game time (POWER_UP_PAIR_MS)
POWER_UP_KINDS = ["tank", "star", "helmet"]  # VERSUS_POWER_UPS
START_SPARE_LIVES = 2  # spare lives at the start, besides the tank in play
HELMET_S = 10  # a helmet's shield (HELMET_POWERUP_DURATION, about 10 s)
COLLECT_PAIR_S = 5  # the collect game: a pair of power-ups every this many seconds (COLLECT_PAIR_MS)
REAPPEAR_S = 1.2  # a destroyed player tank reappears at its start after about this long (pinned by test_versus)
# Positions in a view: the reader at the bottom, the opponent at the top (VIEW_SPAWNS, BOTTOM_EAGLE, TOP_EAGLE).
MY_START = {"x": 64, "y": 192}
THEIR_START = {"x": 128, "y": 0}
MY_EAGLE = {"x": 96, "y": 192}
THEIR_EAGLE = {"x": 96, "y": 0}

# The versus prompt's own version: the rules and turn text of this module (prompt v1.2 stays the main game's).
VERSUS_PROMPT_VERSION = "versus-2"
# versus-3 (on trial; user 2026-11-03: "the duel hint also worth trying i think, maybe for map 12 first"): versus-2 plus
# the quickest route of several drives, through brick where quicker, to a spot that can shoot the opponent's eagle.
# versus-4 (on trial; user 2026-11-03: "yes we should build the fix"): versus-3 with, for every spot, line and route to an
# eagle, when a shot from there would hit it, the drive and the shooting together (the engine plays the shots out:
# brick far away takes longer, each next shot waiting for the last bullet to land); spots and routes listed by it.
# versus-5 (on trial; user 2026-11-04: "yes to the two open from earlier"): versus-4, but a drive shorter than 0.05
# cells in a route is given to two places ("down 0.03 cells") instead of "0.0 cells", which no reply can give (a
# drive needs cells > 0). Such a drive moves the tank less than half a frame's travel, so it ends at once (env.ts
# releaseReachedGoals) and the turn after it is the route's.
VERSUS_PROMPTS = ("versus-2", "versus-3", "versus-4", "versus-5")
ROUTE_PROMPTS = ("versus-3", "versus-4", "versus-5")  # the views carry baseRoute
HIT_TIME_PROMPTS = ("versus-4", "versus-5")  # the views carry shootTicks
SMALL_DRIVE_CELLS = 0.05  # versus-5: drives shorter than this are given to two places
# The collect game's prompt (build_collect_rules, render_versus_turn with game="collect").
COLLECT_PROMPT_VERSION = "collect-2"  # collect-1 (the 12-game sample of 2026-11-03) lacked the facts that end waiting

FLIP = {"up": "down", "down": "up", "left": "right", "right": "left", "stop": "stop"}


def turn_action(action: dict[str, Any]) -> dict[str, Any]:
    """An action given in P2's turned view, as the game takes it."""
    out = dict(action)
    for key in ("move", "face"):
        if out.get(key) in FLIP:
            out[key] = FLIP[out[key]]
    return out


def build_versus_rules(decision_ticks: int, max_seconds: float, version: str = VERSUS_PROMPT_VERSION) -> str:
    """The system prompt for both players (it is the same text for both). versus-3 adds the eagle routes, versus-4 when
    a shot at an eagle would hit it."""
    text = _versus2_rules(decision_ticks, max_seconds)
    if version == "versus-2":
        return text
    if version not in ROUTE_PROMPTS:
        raise ValueError(f"unknown versus prompt {version!r}; use one of {VERSUS_PROMPTS}")
    for old, new in (
        ("how many brick layers are in the way (about one shot each).\n",
         "how many brick layers are in the way (about one shot each). When no such spot is one straight drive away, or a "
         "longer way is quicker, it also gives the quickest route of several drives to one.\n"),
        ("as soon as your gun can fire, and again whenever it can during the turn.\n",
         "as soon as your gun can fire, and again whenever it can during the turn.\n"
         "- A drive marked FIRING (in a route of several drives) has brick layers in the way: give it with \"fire\": true, and "
         "your gun shoots away each layer as your tank reaches it, about one layer per reload "
         f"({PLAYER_RELOAD_MS['basic']} ms), while the tank drives on through the gap. These routes never shoot toward your "
         "own eagle.\n"),
        ("Spots you can shoot from by just turning are in LINES OF FIRE.\n",
         "Spots you can shoot from by just turning are in LINES OF FIRE. When no spot one straight drive away has a line to "
         "the opponent's eagle, or a longer way is quicker, it also gives the quickest route of several drives (through "
         "brick where that is quicker) to a spot that has one, with the time to get there and the brick layers left in the "
         "shot's way. Routes don't count tanks or sliding on ice, and are worked out again every turn, so drive the first "
         "part and look again.\n"),
        ("or else its quickest spot one straight drive away from which its bullets reach your eagle;",
         "or else its quickest spot one straight drive away from which its bullets reach your eagle, and how soon it could "
         "reach one by any route;"),
    ):
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    if version == "versus-3":
        return text
    for old, new in (
        ("When no such spot is one straight drive away, or a longer way is quicker, it also gives the quickest route of several "
         "drives to one.\n",
         "When no such spot is one straight drive away, or a longer way is quicker, it also gives the quickest route of several "
         "drives to one. Each says when your shot would hit the eagle, the drive and the shooting together, and they are "
         "listed by it: brick far from your gun takes much longer to shoot through than brick close to it, because each next "
         "shot waits for the last bullet to land.\n"),
        ("and the quickest spots from which your bullets reach the opponent's eagle, with the brick layers in the way, computed "
         "by the game engine for where the tanks are now.",
         "and the spots from which a shot of yours would hit the opponent's eagle soonest, with the brick layers in the way and "
         "when that shot would hit it, computed by the game engine for where the tanks are now: it plays the shots out (the "
         "drive, the turn, then one shot per brick layer, each next shot waiting for the reload and for the last bullet to "
         "land)."),
        ("with the time to get there and the brick layers left in the shot's way.",
         "with the time to get there, the brick layers left in the shot's way, and when the shot would hit the eagle."),
        ("the shots you have at the opponent or at its eagle by just turning,",
         "the shots you have at the opponent or at its eagle by just turning (with when a shot at the eagle would hit it),"),
        ("or else its quickest spot one straight drive away from which its bullets reach your eagle, and how soon it could "
         "reach one by any route;",
         "or else the spot one straight drive away from which its shot would hit your eagle soonest, and how soon it could "
         "reach one by any route, each with when that shot would hit;"),
    ):
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    return text


def _versus2_rules(decision_ticks: int, max_seconds: float) -> str:
    """Prompt versus-2's rules (locked for the duel results of 2026-11-03)."""
    ms = decision_ticks * FRAME_MS
    per_turn = cells_per_turn(SPEED_PX_PER_MS["player"], decision_ticks)
    bullet = cells_per_turn(PLAYER_BULLET_PX_PER_MS["basic"], decision_ticks)
    bullet_star = cells_per_turn(PLAYER_BULLET_PX_PER_MS["fast"], decision_ticks)
    kinds = ", ".join(POWER_UP_KINDS[:-1]) + f" or {POWER_UP_KINDS[-1]}"
    close = ENEMY_FIRE_RANGE_PX // CELL
    return f"""You are playing a duel in Battle City, the 1985 NES tank game: your tank against one opponent tank, with no other tanks on the map. Each of you defends your own eagle and attacks the other's.

HOW TURNS WORK
- Each turn you get the current state of the game and choose one action. The game is paused while you and the opponent decide; you both decide about the same moment, without seeing each other's answer.
- Your action is then held for {decision_ticks} frames ({ms:.0f} ms of game time; 60 frames = 1 second), while the opponent's action plays at the same time, and you get the next state.
- In one turn you drive {per_turn:.1f} cells. Your bullet flies {bullet:.1f} cells per turn ({bullet_star:.1f} once you have a star). The opponent's tank is the same as yours: the same speeds and the same rules.
- Times up to one turn are given in frames ({decision_ticks} frames = 1 turn); longer times in turns.

THE DUEL
- The map is the same from both sides: its top half is its bottom half turned around (180 degrees about the centre). You see it from your side: you start at the bottom ({_pos(MY_START)}, facing up) and your eagle is at the bottom ({_pos(MY_EAGLE)}); the opponent starts at the top ({_pos(THEIR_START)}, facing down) and its eagle is at the top ({_pos(THEIR_EAGLE)}). The opponent sees the same game from its side, turned around, so to it, its own eagle is at the bottom.
- The opponent is another AI player. It gets these same rules and the same kind of information each turn, from its side. You cannot talk to each other or see each other's plans.
- You win as soon as a bullet hits the opponent's eagle, or the opponent is destroyed with no spare lives left. You lose the same ways: when a bullet hits your eagle - ANY bullet, including your own - or when you are destroyed with no spare lives left. If both happen at the same moment, the game is a draw.
- The game lasts at most {max_seconds:.0f} s of game time (shown each turn). If time runs out, the game is a draw.
- You each start with {START_SPARE_LIVES} spare lives besides the tank you play. Your bullet destroys the opponent's tank unless it has a shield, and its bullet destroys yours. Your own bullets can't hit you.
- When destroyed, you reappear at your start position (facing up) after about 1.2 s if you have a spare life, with a shield for about 2 s. Reappearing uses up that spare life. While shielded, bullets cannot hurt you, and your tank still stops them. The same goes for the opponent, at its start position.
- While you are destroyed your action has no effect. If you reappear during a turn, the action you chose starts working at that moment.
- Each eagle is 2 x 2 cells, with a brick wall around it, usually one cell (2 brick layers) thick. A bullet that reaches an eagle destroys it; a tank can't drive onto one. Any hole shot through the wall exposes the eagle.
- Tanks block each other: you can't drive through the opponent, and your tank stops its bullets (it is destroyed unless shielded). Your bullets and the opponent's cancel each other when they meet, like any two bullets.

HOW TO PLAY WELL
1. Your eagle comes first. One bullet that reaches it loses the game at once, whoever fired it. Watch its wall report, and the opponent's lines of fire toward it (DANGER says when the opponent faces your eagle).
2. The opponent's eagle is the quickest way to win. WHERE TO SHOOT FROM gives the spots from which your bullets reach it and how many brick layers are in the way (about one shot each).
3. When the opponent faces you with a clear shot, act at once: shoot it, or get out of its line (DANGER gives the ways). When you are exactly lined up with it (your bullet paths at most {BULLET_WIDTH_PX} px apart), your bullets meet head-on and both vanish. So when you both keep firing guns with the same number of stars, your bullets keep cancelling and neither of you can hit the other, however long you stay. Don't wait in such a standoff: step out of its line, then attack it from the side or go for its eagle. When you are not exactly lined up, the two bullets pass each other, and a bullet flies on after its tank is destroyed, so a shot it fires before yours lands still hits you.
4. Keep your gun ready. You have one bullet at a time (two with 2 stars). Fire when your first hit is the opponent, its eagle, or a brick in your way. A shot at a far wall or the map edge keeps your gun busy until it lands.
5. Don't throw lives away. Before every drive, check DRIVING: a drive that ends in the opponent's line of fire leaves you there, facing the way you drove, until your next answer. When you are destroyed with no spare lives left, you lose; while you wait to reappear, nobody guards your eagle.
6. Take power-ups when it is safe (POWER-UPS gives the way to each, and how long the opponent needs to reach it).

POWER-UPS (drive onto one to take it)
- Every {POWER_UP_PAIR_S} s of game time, two power-ups of the same kind appear at two spots that mirror each other through the centre of the map, so you are as close to one as the opponent is to the other. The kind is chosen at random: {kinds}. A new pair replaces any left from the last one.
- tank: +1 spare life. helmet: a shield for about {HELMET_S} s. star: you start with 0 stars and each star adds one. 1 star: faster bullets and {PLAYER_RELOAD_MS["fast"]} ms reload. 2 stars: {PLAYER_BULLET_LIMIT["power"]} bullets in flight. 3 stars: your bullets also break steel.
- A power-up is drawn 2 x 2 cells, but you take it as soon as your tank touches its middle: the 1 x 1 cell at its centre (a power-up at row 19.0, col 15.0 has its middle at rows 19.5-20.5, cols 15.5-16.5). Power-ups appear where part of that middle lies over brick, steel, water or an eagle, so some sides of a power-up are blocked: come at it from an open side, or shoot the brick away first. Each turn says what lies under it.

THE MAP AND POSITIONS
- {MAP_CELLS} x {MAP_CELLS} cells, each {CELL} px. Row 0 is the top edge and row 25 the bottom; col 0 is the left edge. "up" means toward row 0, "left" toward col 0.
- Every tank is 2 x 2 cells. Its position is its top-left corner, to one decimal: a tank at row 20.0, col 9.5 covers rows 20.0-22.0 and cols 9.5-11.5.
- The map rounds every tank position to the nearest whole cell, so trust the numbers in the text over the map when they differ by a fraction of a cell. A bullet is tiny: its listed position is its centre, and the map draws it in the cell that holds that centre.
- Map symbols: # brick, + partly destroyed brick, @ steel, ~ water, : ice, % forest, . open ground, E your eagle, T the opponent's eagle (X once destroyed), ? power-up (drawn only where nothing solid lies under it), o tank appearing, * bullet.
- Tanks are drawn as their label plus a facing arrow (^ v < >) in the top-right cell: "1^" over "11" is you facing up, "2v" over "22" is the opponent facing down.
- brick: stops tanks and bullets. Each shot that hits it removes a 4-px layer (half a cell) about a tank wide.
- steel: stops tanks and bullets. Only a tank with 3 stars can shoot through it.
- water: stops tanks; bullets fly over it.
- forest: tanks and bullets pass through. It would hide tanks, but you are always told where both tanks are.
- ice: your tank keeps sliding about 2 cells after you press a direction on it.

YOUR ACTION
- "move" is one of:
  - "up", "down", "left", "right": drive that way for the whole turn. If you face another way, the first frame turns you (without moving), then you drive. Walls, water, the other tank and the map edge stop you; you then stay in place ("blocked").
  - "face_up", "face_down", "face_left", "face_right": turn in place to face that way, without driving.
  - "stop": stay where you are.
  - A 90-degree turn snaps you onto the 8-px cell grid, which can shift you by up to half a cell; this is how you line up with gaps between walls.
- "cells": with "up", "down", "left" or "right", how many cells to drive before stopping, e.g. 0.8 or 7.0; null to keep driving for the whole turn. It is measured from where your tank is when your answer takes effect, and the tank stops within 0.05 cells of that point, still facing that way, unless something blocks it first (on ice it slides on). In one turn you drive at most {per_turn:.1f} cells, so a longer drive takes several turns: give the distance still to go each turn. Use it to stop exactly where you want, e.g. on a spot from WHERE TO SHOOT FROM. With any other move, use null.
- "then_face": with "up", "down", "left" or "right" and a number in "cells": turn to face this way the moment the drive ends (when it has gone that far, or is blocked); null otherwise. Use it to step into a line and face the target in the same answer, e.g. {{"move": "down", "cells": 1.3, "then_face": "left", "fire": true}}: drive down 1.3 cells, turn left, fire. With "then_face", "fire" holds until the turn, so your bullet isn't spent on the way. The turn snaps you onto the cell grid like any 90-degree turn. The turn happens only if the drive ends within this turn (at most {per_turn:.1f} cells of driving).
- "fire": true shoots straight ahead, in the direction you face after this turn's move (after "then_face", if given), as soon as your gun can fire, and again whenever it can during the turn.
- Your gun can fire when it has reloaded AND your previous bullet is gone. Reloading starts when you fire and takes {PLAYER_RELOAD_MS["basic"]} ms ({PLAYER_RELOAD_MS["fast"]} ms once you have a star). With 2 or more stars you can have {PLAYER_BULLET_LIMIT["power"]} bullets in flight.
- A bullet stops at the first tank, brick, steel, eagle or map edge in its path. Two bullets that meet cancel each other, so you can shoot down an incoming bullet.
- A bullet's path is only 3 px wide and leaves from the middle of the tank's front. It hits a tank only if that path crosses the tank's 2 x 2 cells. So when you and the opponent are not exactly lined up, it can have a clear shot at you while your shot back is blocked by brick, or the other way round.

WHAT YOU ARE TOLD EACH TURN
- RIGHT NOW, at the top: the most urgent things this turn: a bullet that will hit an eagle, a bullet of the opponent's that hits you this turn, the opponent facing you with a clear shot, a clear shot it has at your eagle by just turning, the shots you have at the opponent or at its eagle by just turning, and whether your gun can fire. Deal with these first.
- Your tank, your eagle and its wall side by side (intact, damaged with how many of its pieces are left, or OPEN), the opponent's tank, its eagle and wall, every bullet and power-up, with positions and where they are relative to you.
- LINES OF FIRE: what a bullet from your gun would hit first if you faced each direction, computed by the game engine; and the same for the opponent's gun. Distances are from the front of the tank, and directions that need a 90-degree turn are measured from where the turn's snap would put it. Trust this over your own reading of the map.
- DRIVING: for each direction, how far you can drive before brick, steel, water, an eagle or the map edge stops you (the other tank is not counted), and where you would enter the opponent's line of fire on the way, for where it is and faces now. Only the part of its line within {close} cells in front of it counts. Directions that need a 90-degree turn are measured from where the turn's snap would put you.
- POWER-UPS: each one's middle, what lies under it, the quickest way for you to take it as straight drives, and how long the opponent's quickest way takes, computed by the game engine. Routes don't count tanks, which move, or sliding on ice; they are worked out again every turn, so drive the first part and look again.
- WHERE TO SHOOT FROM: the quickest spot one straight drive away from which, after turning to face it, your first hit is the opponent; and the quickest spots from which your bullets reach the opponent's eagle, with the brick layers in the way, computed by the game engine for where the tanks are now. Each says how far and how long, and whether the opponent's line of fire covers the spot. Drive there and turn in one answer: "cells" set to that distance and "then_face" to the way to face, with "fire": true; stopping within half a cell of the spot is enough, because the turn snaps you onto it. Spots you can shoot from by just turning are in LINES OF FIRE.
- DANGER: the opponent's bullets that will hit you if you stay where you are, with the ways out (shoot it down, or which sideways moves are clear and fast enough); the opponent facing you (at most {DANGER_BRICKS_TO_YOU} brick layers in between), or able to hit you with a clear shot by just turning; the ways it can aim at your eagle by just turning (at most {DANGER_BRICKS_TO_EAGLE} brick layers in between), or else its quickest spot one straight drive away from which its bullets reach your eagle; and, while you are destroyed, whether it is aimed at your start position.
- Your last few turns with what happened, and the plan you wrote last turn.

YOUR ANSWER
Reply with a JSON object: {{"plan": "...", "move": "...", "fire": true or false, "cells": a number or null, "then_face": "up", "down", "left", "right" or null}}.
- plan: what you are doing and why, in at most two short sentences, e.g. "Break through the wall left of their eagle from row 1, col 10, then shoot the eagle." It is shown to you next turn and is your only memory between turns.
- Never fire in a direction whose line of fire hits your own eagle or its wall."""


def build_collect_rules(decision_ticks: int, max_seconds: float, hit: str = "respawn") -> str:
    """The collect game's system prompt for both players: the most power-ups in the time limit wins. hit is what a hit on
    the other tank does: "respawn" (it goes back to its start) or "freeze" (it can't drive for a second)."""
    ms = decision_ticks * FRAME_MS
    per_turn = cells_per_turn(SPEED_PX_PER_MS["player"], decision_ticks)
    bullet = cells_per_turn(PLAYER_BULLET_PX_PER_MS["basic"], decision_ticks)
    close = ENEMY_FIRE_RANGE_PX // CELL
    if hit == "respawn":
        hits = ("- Your bullet sends the opponent's tank back to its start unless it has a shield, and its bullet does the same "
                f"to yours: the tank is destroyed and reappears at its start position after about {REAPPEAR_S:g} s, with a shield for about "
                "2 s. Lives never run out, and points are kept. While shielded, bullets cannot hurt you, and your tank still "
                "stops them. Your own bullets can't hit you. Both tanks also start the game with that 2-s shield.\n"
                "- While your tank is destroyed your action has no effect. If it reappears during a turn, the action you chose "
                "starts working at that moment.")
        tactic = ("A hit costs the tank it sends back the wait to reappear plus the drive from its start; RIGHT NOW and DANGER "
                  "say how much, in turns, for the power-ups on the map. Shoot the opponent when that wins you a power-up it "
                  "would otherwise take first, and don't stop in its line of fire")
    else:
        hits = (f"- Your bullet freezes the opponent's tank for {FREEZE_S:g} s unless it has a shield, and its bullet does the "
                "same to yours: a frozen tank can't drive (it can still turn and fire). While shielded, bullets cannot hurt you, "
                "and your tank still stops them. Your own bullets can't hit you. Both tanks start with a shield for about 2 s.")
        tactic = (f"A frozen tank loses {FREEZE_S:g} s of driving: freeze the opponent when that wins you a power-up it would "
                  "otherwise take first, and don't stop in its line of fire")
    return f"""You are playing a power-up race in Battle City, the 1985 NES tank game: your tank against one opponent tank, with no other tanks on the map. Power-ups keep appearing; whoever has taken more of them when the time runs out wins.

HOW TURNS WORK
- Each turn you get the current state of the game and choose one action. The game is paused while you and the opponent decide; you both decide about the same moment, without seeing each other's answer.
- Your action is then held for {decision_ticks} frames ({ms:.0f} ms of game time; 60 frames = 1 second), while the opponent's action plays at the same time, and you get the next state.
- In one turn you drive {per_turn:.1f} cells. Your bullet flies {bullet:.1f} cells per turn. The opponent's tank is the same as yours: the same speeds and the same rules.
- Times up to one turn are given in frames ({decision_ticks} frames = 1 turn); longer times in turns.

THE GAME
- The map is the same from both sides: its top half is its bottom half turned around (180 degrees about the centre). You see it from your side: you start at the bottom ({_pos(MY_START)}, facing up); the opponent starts at the top ({_pos(THEIR_START)}, facing down). The opponent sees the same game from its side, turned around, so to it, it starts at the bottom. There are no eagles in this game.
- The opponent is another AI player. It gets these same rules and the same kind of information each turn, from its side. You cannot talk to each other or see each other's plans.
- Every {COLLECT_PAIR_S} s of game time, two power-ups appear at two spots that mirror each other through the centre of the map, so you are as close to one as the opponent is to the other. The first pair appears as the game starts, and pairs keep coming until the time runs out (each turn says when the next one is due). The spots are picked at random from the places a power-up can appear. A power-up stays until someone takes it.
- Each power-up you take scores 1 point, whatever its picture, and does nothing else.
- The game lasts {max_seconds:.0f} s of game time (shown each turn). When the time runs out, whoever has more points wins; equal points is a draw.
{hits}
- Tanks block each other: you can't drive through the opponent, and your tank stops its bullets. Your bullets and the opponent's cancel each other when they meet, like any two bullets.

HOW TO PLAY WELL
1. Every point counts until the very end. Keep collecting even when you lead, and don't stand still while a power-up you can reach is on the map: a lead can melt away, since pairs keep coming.
2. Go for the power-up you get to first (RIGHT NOW names it; POWER-UPS gives both players' times for every one). The opponent can take only one power-up at a time: when it gets to all of them before you, go for one that is not its soonest (RIGHT NOW names its soonest) rather than waiting for the next pair. When there is nothing worth going for, move to where the next pair is closest on average (RIGHT NOW gives the spot and the drives there).
3. {tactic} (DRIVING shows where a drive enters it).
4. When the opponent faces you with a clear shot, act at once: shoot it, or get out of its line (DANGER gives the ways). When you are exactly lined up with it (your bullet paths at most {BULLET_WIDTH_PX} px apart), your bullets meet head-on and both vanish, so if you both keep firing, neither of you can hit the other, however long you stay. Don't wait in such a standoff: the power-ups won't wait.
5. Keep your gun ready. You have one bullet at a time. A shot at a far wall or the map edge keeps your gun busy until it lands. Shoot away brick that blocks your way to a power-up.

POWER-UPS (drive onto one to take it)
- A power-up is drawn 2 x 2 cells, but you take it as soon as your tank touches its middle: the 1 x 1 cell at its centre (a power-up at row 19.0, col 15.0 has its middle at rows 19.5-20.5, cols 15.5-16.5). Power-ups appear where part of that middle lies over brick, steel or water, so some sides of a power-up are blocked: come at it from an open side, or shoot the brick away first. Each turn says what lies under it.
- Routes may go through brick. A drive marked FIRING has brick layers in the way: give it with "fire": true, and your gun shoots away each layer as your tank reaches it, about one layer per reload ({PLAYER_RELOAD_MS["basic"]} ms), while the tank drives on through the gap.

THE MAP AND POSITIONS
- {MAP_CELLS} x {MAP_CELLS} cells, each {CELL} px. Row 0 is the top edge and row 25 the bottom; col 0 is the left edge. "up" means toward row 0, "left" toward col 0.
- Every tank is 2 x 2 cells. Its position is its top-left corner, to one decimal: a tank at row 20.0, col 9.5 covers rows 20.0-22.0 and cols 9.5-11.5.
- The map rounds every tank position to the nearest whole cell, so trust the numbers in the text over the map when they differ by a fraction of a cell. A bullet is tiny: its listed position is its centre, and the map draws it in the cell that holds that centre.
- Map symbols: # brick, + partly destroyed brick, @ steel, ~ water, : ice, % forest, . open ground, ? power-up (drawn only where nothing solid lies under it), o tank appearing, * bullet.
- Tanks are drawn as their label plus a facing arrow (^ v < >) in the top-right cell: "1^" over "11" is you facing up, "2v" over "22" is the opponent facing down.
- brick: stops tanks and bullets. Each shot that hits it removes a 4-px layer (half a cell) about a tank wide.
- steel: stops tanks and bullets.
- water: stops tanks; bullets fly over it.
- forest: tanks and bullets pass through. It would hide tanks, but you are always told where both tanks are.
- ice: your tank keeps sliding about 2 cells after you press a direction on it.

YOUR ACTION
- "move" is one of:
  - "up", "down", "left", "right": drive that way for the whole turn. If you face another way, the first frame turns you (without moving), then you drive. Walls, water, the other tank and the map edge stop you; you then stay in place ("blocked").
  - "face_up", "face_down", "face_left", "face_right": turn in place to face that way, without driving.
  - "stop": stay where you are.
  - A 90-degree turn snaps you onto the 8-px cell grid, which can shift you by up to half a cell; this is how you line up with gaps between walls.
- "cells": with "up", "down", "left" or "right", how many cells to drive before stopping, e.g. 0.8 or 7.0; null to keep driving for the whole turn. It is measured from where your tank is when your answer takes effect, and the tank stops within 0.05 cells of that point, still facing that way, unless something blocks it first (on ice it slides on). In one turn you drive at most {per_turn:.1f} cells, so a longer drive takes several turns: give the distance still to go each turn. Use it to stop exactly where you want, e.g. on a power-up's middle or on a spot from WHERE TO SHOOT FROM. With any other move, use null.
- "then_face": with "up", "down", "left" or "right" and a number in "cells": turn to face this way the moment the drive ends (when it has gone that far, or is blocked); null otherwise. Use it to step into a line and face the target in the same answer, e.g. {{"move": "down", "cells": 1.3, "then_face": "left", "fire": true}}: drive down 1.3 cells, turn left, fire. With "then_face", "fire" holds until the turn, so your bullet isn't spent on the way. The turn snaps you onto the cell grid like any 90-degree turn. The turn happens only if the drive ends within this turn (at most {per_turn:.1f} cells of driving).
- "fire": true shoots straight ahead, in the direction you face after this turn's move (after "then_face", if given), as soon as your gun can fire, and again whenever it can during the turn.
- Your gun can fire when it has reloaded AND your previous bullet is gone. Reloading starts when you fire and takes {PLAYER_RELOAD_MS["basic"]} ms.
- A bullet stops at the first tank, brick, steel or map edge in its path. Two bullets that meet cancel each other, so you can shoot down an incoming bullet.
- A bullet's path is only 3 px wide and leaves from the middle of the tank's front. It hits a tank only if that path crosses the tank's 2 x 2 cells. So when you and the opponent are not exactly lined up, it can have a clear shot at you while your shot back is blocked by brick, or the other way round.

WHAT YOU ARE TOLD EACH TURN
- RIGHT NOW, at the top: the most urgent things this turn: a bullet of the opponent's that hits you this turn, the opponent facing you with a clear shot, the shot you have at the opponent by just turning (and what a hit would cost it), the soonest power-up you get to before the opponent, the opponent's soonest power-up, where to wait for the next pair when there is nothing worth going for (the spot from which the nearer power-up of a pair is quickest to reach, on average over the places a pair can appear, computed by the game engine), and whether your gun can fire. Deal with these first.
- SCORE: both players' points, the time left and when the next pair of power-ups appears.
- Your tank and the opponent's, every bullet and power-up, with positions and where they are relative to you.
- POWER-UPS: each one's middle, what lies under it, the quickest way for you to take it as straight drives (shooting through brick where that is quicker), how long the opponent's quickest way takes, and who gets there first, computed by the game engine. Routes don't count tanks, which move, or sliding on ice; they are worked out again every turn, so drive the first part and look again.
- LINES OF FIRE: what a bullet from your gun would hit first if you faced each direction, computed by the game engine; and the same for the opponent's gun. Distances are from the front of the tank, and directions that need a 90-degree turn are measured from where the turn's snap would put it. Trust this over your own reading of the map.
- DRIVING: for each direction, how far you can drive before brick, steel, water or the map edge stops you (the other tank is not counted), and where you would enter the opponent's line of fire on the way, for where it is and faces now. Only the part of its line within {close} cells in front of it counts. Directions that need a 90-degree turn are measured from where the turn's snap would put you.
- WHERE TO SHOOT FROM: the quickest spot one straight drive away from which, after turning to face it, your first hit is the opponent, computed by the game engine for where the tanks are now, with how far and how long, and whether the opponent faces the spot. Spots you can shoot from by just turning are in LINES OF FIRE.
- DANGER: the opponent's bullets that will hit you if you stay where you are, with the ways out (shoot it down, or which sideways moves are clear and fast enough); the opponent facing you (at most {DANGER_BRICKS_TO_YOU} brick layers in between) and what its hit would cost you, or able to hit you with a clear shot by just turning; and, while your tank is away, whether it is aimed at your start position.
- Your last few turns with what happened, and the plan you wrote last turn.

YOUR ANSWER
Reply with a JSON object: {{"plan": "...", "move": "...", "fire": true or false, "cells": a number or null, "then_face": "up", "down", "left", "right" or null}}.
- plan: what you are doing and why, in at most two short sentences, e.g. "Take the power-up at row 14, col 6 before the opponent, then head for the one at row 20." It is shown to you next turn and is your only memory between turns."""


# ---- One turn ----

def _lane_text(lane: dict[str, Any], whose: str, hit_in: str = "") -> str:
    """What a bullet from a gun hits first one way (a view's sight). `whose` is "you" for the reader's gun and
    "it" for the opponent's: the other tank is then "the opponent" or "YOU". `hit_in`: versus-4, when a shot at the
    eagle that way would hit it."""
    d = lane["distance"] / CELL
    kind, base = lane["kind"], lane.get("base")
    if kind == "bot":
        target = "the opponent" if whose == "you" else "YOU"
    elif base == "theirs":
        target = "THE OPPONENT'S EAGLE" if whose == "you" else "its own eagle"
    elif base == "yours":
        target = "YOUR OWN EAGLE - never fire this way" if whose == "you" else "YOUR EAGLE"
    else:
        target = {"steel": "steel", "edge": "the map edge"}[kind]
    hit = f"; {hit_in}" if hit_in else ""
    if not lane["bricks"]:
        clear = ", clear shot" if kind == "bot" or base else ""
        return f"{target} at {d:.1f} cells{clear}{hit}"
    first = f"brick at {(lane.get('brickDistance') or 0) / CELL:.1f} cells"
    if kind == "bot" or base:
        return f"{first}; behind it {target} at {d:.1f} cells (about {_plural(lane['bricks'], 'shot')} to break through{hit})"
    return first


def _dodges(dodges: list[dict[str, Any]], decision_ticks: int, deadline: int | None) -> tuple[list[str], list[str]]:
    """Sideways moves out of a line: the ways out, and the ruled-out moves, as short phrases."""
    good, bad = [], []
    for d in dodges:
        clear_after = f"clear of its line after {d['distance'] / CELL:.1f} cells, {_turns(d['ticks'], decision_ticks)}"
        if not d["clear"]:
            bad.append(f"move {d['direction']} (something stops you before you are out of its line)")
        elif deadline is not None and d["ticks"] >= deadline:
            bad.append(f"move {d['direction']} (too slow: {clear_after})")
        else:
            good.append(f"move {d['direction']} ({clear_after})")
    return good, bad


def _who_fired(b: dict[str, Any]) -> str:
    return {0: "your", 1: "the opponent's"}.get(b.get("owner"), "a")


def _tank_line(t: dict[str, Any] | None, player: dict[str, Any], obs: dict[str, Any], decision_ticks: int, mine: bool,
               ref: dict[str, Any] | None, collect: bool = False) -> str:
    """YOU or THE OPPONENT: where the tank is, its gun, shield, stars and spare lives (none in the collect game, where
    lives never run out); or when it reappears."""
    who, start = ("YOU", MY_START) if mine else ("THE OPPONENT", THEIR_START)
    face = "up" if mine else "down"
    lives = player["lives"]
    if t is None and collect:
        due = (player.get("spawn") or {}).get("reappearIn")
        when = f"in {_turns(due / FRAME_MS, decision_ticks)}" if due is not None else "now (spawn animation)"
        return f"{who}: SENT BACK BY A HIT. {'You reappear' if mine else 'It reappears'} at {_pos(start)} facing {face} {when}."
    if t is None:
        if player["state"] == "respawning" and lives > 0:
            due = (player.get("spawn") or {}).get("reappearIn")
            when = f"in {_turns(due / FRAME_MS, decision_ticks)}" if due is not None else "soon"
            left = lives - 1
            return (f"{who}: DESTROYED. {'You reappear' if mine else 'It reappears'} at {_pos(start)} facing {face} {when}, "
                    f"using up one of {'your' if mine else 'its'} {_lives(lives)} ({left} left after that).")
        if player["state"] == "spawning":
            return f"{who}: reappearing at {_pos(start)} right now (spawn animation). Spare lives {lives}."
        return f"{who}: DESTROYED with no spare lives left."
    own = [b for b in obs["bullets"] if b["tankId"] == t["id"]]
    limit = PLAYER_BULLET_LIMIT[t["level"]]
    ready = _gun_ready_in(obs, t)
    gun = "gun ready" if ready == 0 else ("can't fire until its bullet in flight is gone" if ready is None and not mine else
                                          "can't fire until your bullet in flight is gone" if ready is None else
                                          f"reloading, ready in {_turns(ready, decision_ticks)}")
    shield = f", shield for {_turns(t['helmet'] / FRAME_MS, decision_ticks)}" if t["helmet"] > 0 else ""
    where = _pos(t) + ("" if mine else _relative(t, ref, "you"))
    if collect:
        frozen = f", FROZEN for {_turns(t['frozen'] / FRAME_MS, decision_ticks)} (can't drive)" if t["frozen"] > 0 else ""
        return f"{who}: {where}, facing {t['direction']} - {gun}, bullets in flight {len(own)} of {limit}{shield}{frozen}"
    return (f"{who}: {where}, facing {t['direction']} - {_plural(STARS[t['level']], 'star')} - {gun}, bullets in flight "
            f"{len(own)} of {limit}{shield} - spare lives {lives}")


def _eagle_line(obs: dict[str, Any], mine: bool) -> str:
    eagle = obs["eagle"] if mine else obs["topEagle"]
    view = obs if mine else {**obs, "eagle": eagle}
    name = "YOUR EAGLE" if mine else "THE OPPONENT'S EAGLE"
    if eagle["broken"]:
        return f"{name}: {_pos(eagle)} (2 x 2 cells), DESTROYED."
    return f"{name}: {_pos(eagle)} (2 x 2 cells), intact. Its wall: {_wall_text(view)}."


def _middle(obs: dict[str, Any], p: dict[str, Any]) -> str:
    """Where a power-up is taken (its centred 8 x 8 px) and what solid lies under that middle (as _power_up_middle,
    naming the eagles, which the view's terrain draws as steel)."""
    top, left = p["y"] + TANK_PX / 4, p["x"] + TANK_PX / 4
    text = f"Its middle: rows {top / CELL:.1f}-{(top + CELL) / CELL:.1f}, cols {left / CELL:.1f}-{(left + CELL) / CELL:.1f}"
    eagles = [(name, e) for name, e in (("your eagle", obs.get("eagle")), ("the opponent's eagle", obs.get("topEagle")))
              if e is not None]
    names = {"#": "brick", "@": "steel", "~": "water"}
    found: list[str] = []
    covered = 0
    for dy, dx in ((0, 0), (0, 4), (4, 0), (4, 4)):
        box = (left + dx, top + dy, left + dx + 4, top + dy + 4)
        here = [name for name, e in eagles if _overlaps(box, (e["x"], e["y"], e["x"] + TANK_PX, e["y"] + TANK_PX))]
        if not here:
            here = [names[ch] for ch in dict.fromkeys(_cells(obs["terrain"], *box)) if ch in names]
        covered += bool(here)
        found += here
    if not found:
        return text + ", open on all sides."
    return f"{text}, with {' and '.join(dict.fromkeys(found))} under {covered} of its 4 quarters."


def _map_lines(obs: dict[str, Any], labels: Labels) -> list[str]:
    lines = _render_map(obs, labels)
    e = obs.get("topEagle")
    if e is None:  # the collect game has no eagles
        return lines
    r0, c0 = int(e["y"] // CELL), int(e["x"] // CELL)
    mark = "X" if e["broken"] else "T"
    for r in (r0, r0 + 1):
        row = lines[2 + r]
        lines[2 + r] = row[: 4 + c0] + mark * 2 + row[4 + c0 + 2:]
    return lines


def _drives_text(legs_in: list[dict[str, Any]], small: bool = False) -> str:
    """An engine route to a spot as the drives to give ("left 3.0 cells, then up 2.0 cells FIRING through 2 brick layers"),
    the first few of a long one, with the count when there are more than two. small (versus-5): a drive shorter than
    SMALL_DRIVE_CELLS to two places, at least 0.01, so it never reads "0.0 cells"."""
    legs = []
    for leg in legs_in:
        bricks = leg.get("bricks") or 0
        cells = leg["distance"] / CELL
        amount = f"{max(cells, 0.01):.2f}" if small and cells < SMALL_DRIVE_CELLS else f"{cells:.1f}"
        legs.append(f"{leg['direction']} {amount} cells" + (f" FIRING through {_plural(bricks, 'brick layer')}"
                                                       if bricks else ""))
    total = len(legs)
    if total > ROUTE_DRIVES_SHOWN:
        legs = legs[:ROUTE_DRIVES_SHOWN - 1] + [f"{total - ROUTE_DRIVES_SHOWN + 1} more drives"]
    drives = f" ({total} drives)" if total > 2 else ""
    return f"{', then '.join(legs)}{drives}"


def _hit_in(ticks: float, decision_ticks: int, whose: str = "your") -> str:
    """versus-4: when a shot at an eagle would hit it, from now: "your" shot at the opponent's eagle, "its" at yours."""
    eagle = "the eagle" if whose == "your" else "your eagle"
    return f"{whose} shot would hit {eagle} about {_turns(ticks, decision_ticks)} from now"


def _base_route_text(route: dict[str, Any], decision_ticks: int, hits: bool = False, small: bool = False) -> str:
    """versus-3: the engine's quickest route of several drives to a spot with a line to a base (view baseRoute);
    `hits` (versus-4): with when the shot from there would hit the eagle; `small` (versus-5): see _drives_text."""
    cover = ("a clear shot" if not route["bricks"]
             else f"{_plural(route['bricks'], 'brick layer')} in the way (about one shot each)")
    when = f"; {_hit_in(route['ticks'] + route['shootTicks'], decision_ticks)}" if hits else ""
    return (f"drive {_drives_text(route['legs'], small)}, then face {route['face']}: {cover}, {route['shot'] / CELL:.1f} cells to "
            f"the eagle; about {_turns(route['ticks'], decision_ticks)} to get there{when}.")


def _quicker_route(tank: dict[str, Any], hits: bool = False) -> dict[str, Any] | None:
    """versus-3: the tank's route of several drives to a spot with a line to the other base, when there is no such spot
    one straight drive away or the route is quicker, counting one reload per brick layer still in the shot's way;
    `hits` (versus-4): quicker to hit the base, by the engine's played-out shots (shootTicks)."""
    route = tank.get("baseRoute")
    if route is None:
        return None
    if hits:
        one = min((s["ticks"] + s["shootTicks"] for s in tank.get("baseShots") or []), default=None)
        return route if one is None or route["ticks"] + route["shootTicks"] < one else None
    reload = math.ceil(PLAYER_RELOAD_MS[tank["level"]] / FRAME_MS - 1e-9)
    one = min((s["ticks"] + s["bricks"] * reload for s in tank.get("baseShots") or []), default=None)
    return route if one is None or route["ticks"] + route["shootTicks"] < one else None


def _waiting_lines(me: dict[str, Any], decision_ticks: int) -> list[str]:
    """The race, when nothing on the map is worth going for: where the next pair is closest on average (view waiting)."""
    w = me.get("waiting")
    if not w:
        return []
    avg = f"the nearer power-up of a pair is about {_turns(w['average'], decision_ticks)} away on average, over the {w['places']} " \
          "pairs of places a pair can appear"
    if not w["legs"] or w["average"] > w["here"] - decision_ticks / 4:
        return [f"You are about as close as anywhere to where the next pair can appear: {avg} "
                f"(from where you are, about {_turns(w['here'], decision_ticks)})."]
    return [f"Where to wait for the next pair: {_pos(w)}. From there {avg}; from where you are, about "
            f"{_turns(w['here'], decision_ticks)}. To get there: drive {_drives_text(w['legs'])} (about "
            f"{_turns(w['ticks'], decision_ticks)})."]


def _power_up_lines(obs: dict[str, Any], me: dict[str, Any] | None, them: dict[str, Any] | None, ref: dict[str, Any],
                    mine_routes: dict, their_routes: dict, decision_ticks: int, collect: bool = False) -> list[str]:
    """POWER-UPS: each one's middle and both players' quickest routes. In the collect game a power-up is only a point,
    so it isn't named, and the list says who gets there first."""
    if not obs["powerUps"]:
        return ["", "POWER-UPS: none on the map right now."] if collect else []
    out = ["", "POWER-UPS (1 point each, the ones you can reach soonest first):" if collect else "POWER-UPS:"]
    ups = obs["powerUps"]
    if collect:
        ups = sorted(ups, key=lambda p: (mine_routes.get((p["x"], p["y"])) is None,
                                         (mine_routes.get((p["x"], p["y"])) or {}).get("ticks", 0)))
    for p in ups:
        what = "power-up" if collect else p["name"]
        line = f"  {what} at {_pos(p)}{_relative(p, ref, 'you')}. {_middle(obs, p)}"
        mine, theirs = mine_routes.get((p["x"], p["y"])), their_routes.get((p["x"], p["y"]))
        if me is not None:
            line += " " + (_route_text(mine, decision_ticks) if mine or not collect else
                           "No route reaches its middle from where you are, even through brick: steel or water walls it off.")
        if them is not None:
            line += (f" The opponent's quickest way takes about {_turns(theirs['ticks'], decision_ticks)}." if theirs
                     else " The opponent has no route to it." if collect else " The opponent has no driving route to it.")
        if collect and me is not None and them is not None and mine and theirs:
            line += (" You get there first." if mine["ticks"] < theirs["ticks"] else " The opponent gets there first."
                     if theirs["ticks"] < mine["ticks"] else " You would arrive at the same time.")
        out.append(line)
    return out


def render_versus_turn(
    obs: dict[str, Any],
    turn: int,
    memory: Memory,
    decision_ticks: int,
    max_seconds: float,
    destroyed: tuple[int, int] = (0, 0),
    game: str = "duel",
    version: str = VERSUS_PROMPT_VERSION,
    hit: str = "respawn",
) -> str:
    """One turn for the player whose view `obs` is (player 0 in it). destroyed = (times you were destroyed so far,
    times the opponent was). game "collect" is the power-up race: no eagles, the score, and the power-ups first."""
    collect = game == "collect"
    v3 = not collect and version in ROUTE_PROMPTS
    # versus-4: when a shot at an eagle would hit it (views shootTicks); turning first takes a frame.
    v4 = not collect and version in HIT_TIME_PROMPTS
    v5 = not collect and version == "versus-5"  # no "0.0 cells" drives

    def hit_by_turning(tank: dict[str, Any], d: str, whose: str = "your") -> str:
        ticks = (tank["sight"][d].get("shootTicks") if v4 else None)
        return "" if ticks is None else _hit_in(ticks + (d != tank["direction"]), decision_ticks, whose)
    # The race: the quickest power-up on the map for some routes (observation pickups), as (ticks, power-up), or None.
    def soonest(routes: list[dict[str, Any]] | None, skip: dict[str, Any] | None = None) -> tuple[int, dict[str, Any]] | None:
        by = {(r["x"], r["y"]): r["ticks"] for r in routes or []}
        found = [(by[(p["x"], p["y"])], p) for p in obs["powerUps"] if (p["x"], p["y"]) in by and p is not skip]
        return min(found, key=lambda x: x[0]) if found else None

    def hit_cost(tank: dict[str, Any], mine: bool) -> str:
        """The race: what a hit on this tank would cost it, by its soonest power-up now and from its start."""
        who, whose, needs = ("you", "your", "need") if mine else ("it", "its", "needs")
        if hit == "freeze":
            return f"A hit would freeze {who} for {FREEZE_S:g} s (no driving)."
        now_, back = soonest(tank.get("pickups")), soonest(tank.get("pickupsFromStart"))
        if now_ is None or back is None:
            return f"A hit would send {who} back to {whose} start ({who} reappear{'' if mine else 's'} after about {REAPPEAR_S:g} s)."
        wait = round(REAPPEAR_S * 60)
        return (f"A hit would send {who} back to {whose} start: {who} reappear{'' if mine else 's'} after about {REAPPEAR_S:g} s, "
                f"then {needs} about {_turns(back[0], decision_ticks)} to {whose} nearest power-up from there: about "
                f"{_turns(wait + back[0], decision_ticks)} in all, instead of about {_turns(now_[0], decision_ticks)} now.")

    labels = Labels()
    me, them = my_tank(obs, 0), my_tank(obs, 1)
    mine, theirs = obs["players"]
    ref = me if me is not None else MY_START
    ready_in = _gun_ready_in(obs, me) if me is not None else None
    bullets = {b["id"]: b for b in obs["bullets"]}

    lines = [f"TURN {turn} - game time {obs['tick'] / 60:.1f} s of at most {max_seconds:.0f} s - map {obs['stage']}"]

    # RIGHT NOW: what can decide the game this turn.
    now: list[str] = []
    for b in [] if collect else obs["bullets"]:
        for which, eagle in (("YOUR EAGLE", obs["eagle"]), ("THE OPPONENT'S EAGLE", obs["topEagle"])):
            ticks = _bullet_at_eagle({**obs, "eagle": eagle}, b)
            if ticks is not None:
                now.append(f"{_who_fired(b).capitalize()} bullet at {_bullet_pos(b)} will hit {which} in "
                           f"{_turns(ticks, decision_ticks)} unless something stops it.")
    if me is not None:
        for threat in me["threats"]:
            b = bullets.get(threat["bulletId"])
            if b is not None and threat["ticks"] <= decision_ticks and me["helmet"] <= threat["ticks"] * FRAME_MS:
                now.append(f"The opponent's bullet hits you this turn, in {_turns(threat['ticks'], decision_ticks)}, "
                           "if you stay put (see DANGER).")
        if them is not None:
            aim = them["aim"]
            if aim["kind"] == "bot" and aim["bricks"] == 0:
                now.append(f"The opponent faces you with a clear shot, {aim['distance'] / CELL:.1f} cells away (see DANGER).")
            for d in sorted(DIRECTIONS, key=lambda d: d != me["direction"]):
                lane = me["sight"][d]
                if lane["kind"] == "bot" and lane["bricks"] == 0:
                    how = "fire" if d == me["direction"] else f"face {d} and fire"
                    shield = " (it has a shield now)" if them["helmet"] > 0 else ""
                    worth = f" {hit_cost(them, False)}" if collect and obs["powerUps"] else ""
                    now.append(f"You have a clear shot at the opponent{shield}: {how} ({lane['distance'] / CELL:.1f} cells).{worth}")
                    break
        for d in sorted(DIRECTIONS, key=lambda d: d != me["direction"]):
            lane = me["sight"][d]
            if lane.get("base") == "theirs" and lane["bricks"] <= DANGER_BRICKS_TO_EAGLE:
                how = "fire" if d == me["direction"] else f"face {d} and fire"
                cover = "a clear shot" if not lane["bricks"] else f"about {_plural(lane['bricks'], 'brick layer')} in the way"
                when = hit_by_turning(me, d)
                when = f"; {when}" if when else ""
                now.append(f"Your line of fire reaches THE OPPONENT'S EAGLE: {how} ({cover}, {lane['distance'] / CELL:.1f} cells{when}).")
                break
        lane = me["sight"][me["direction"]]
        if lane.get("base") == "yours":
            now.append(f"You face YOUR OWN EAGLE: a shot this way hits it (or its wall) - don't fire facing {me['direction']}.")
    if them is not None:
        # The opponent's gun, the way it faces first: what it can hit by just turning.
        for d in sorted(DIRECTIONS, key=lambda d: d != them["direction"]):
            lane = them["sight"][d]
            if lane.get("base") == "yours" and lane["bricks"] == 0:
                how = "faces" if d == them["direction"] else f"can turn to face {d} and hit"
                now.append(f"The opponent {how} YOUR EAGLE with a clear shot ({lane['distance'] / CELL:.1f} cells).")
                break
    # The collect game: who reaches each power-up first, by the engine's quickest routes.
    mine_routes = {(r["x"], r["y"]): r for r in (me or {}).get("pickups") or []}
    their_routes = {(r["x"], r["y"]): r for r in (them or {}).get("pickups") or []}
    first = [(mine_routes[(p["x"], p["y"])]["ticks"], p) for p in obs["powerUps"] if (p["x"], p["y"]) in mine_routes and (
        (p["x"], p["y"]) not in their_routes or mine_routes[(p["x"], p["y"])]["ticks"] < their_routes[(p["x"], p["y"])]["ticks"])]
    next_pair = obs.get("nextPair")
    pair_due = next_pair is not None and obs["tick"] / 60 + next_pair / 1000 < max_seconds
    when = ("as this turn starts" if next_pair is not None and next_pair <= FRAME_MS
            else f"in {next_pair / 1000:.1f} s" if next_pair is not None else "")
    if collect and me is not None and obs["powerUps"]:
        theirs_first = soonest((them or {}).get("pickups"))
        if first:
            ticks, p = min(first, key=lambda x: x[0])
            route = their_routes.get((p["x"], p["y"]))
            other = (f"the opponent needs about {_turns(route['ticks'], decision_ticks)}" if route
                     else "the opponent has no route to it")
            now.append(f"The soonest power-up you get to before the opponent: at {_pos(p)}, about "
                       f"{_turns(ticks, decision_ticks)} ({other}; see POWER-UPS).")
        else:
            now.append("The opponent gets to every power-up on the map before you, but it can take only one at a time.")
        if theirs_first is not None:
            now.append(f"The opponent's soonest power-up: at {_pos(theirs_first[1])}, about "
                       f"{_turns(theirs_first[0], decision_ticks)}.")
        if not first:
            other = soonest(me.get("pickups"), skip=theirs_first[1] if theirs_first else None)
            if other is not None:
                route = their_routes.get((other[1]["x"], other[1]["y"]))
                its = f"the opponent about {_turns(route['ticks'], decision_ticks)}" if route else "the opponent has no route to it"
                now.append(f"Your soonest power-up other than that one: at {_pos(other[1])}, about "
                           f"{_turns(other[0], decision_ticks)} ({its}).")
            else:
                now.append("That is the only power-up on the map you can reach"
                           + (f"; the next pair appears {when}." if pair_due else "."))
                if pair_due:
                    now += _waiting_lines(me, decision_ticks)
    elif collect and me is not None:
        now.append("No power-ups on the map" + (f"; the next pair appears {when}." if pair_due else
                                                  ", and no more pairs come before the time runs out."))
        if pair_due:
            now += _waiting_lines(me, decision_ticks)
    if me is not None:
        now.append(f"Your gun: {_gun_text(ready_in, decision_ticks)}.")
    lines += ["RIGHT NOW:"] + [f"  {n}" for n in now or ["nothing urgent"]] + [""]

    if collect:
        score = obs.get("collected") or [0, 0]
        left = max(0.0, max_seconds - obs["tick"] / 60)
        due = (f"; the next pair appears {when}" if pair_due
               else "; no more pairs before the time runs out" if next_pair is not None else "")
        lines.append(f"SCORE: you {_plural(score[0], 'point')}, the opponent {_plural(score[1], 'point')}; {left:.1f} s left{due}.")
    else:
        lines.append(f"SO FAR: you destroyed the opponent {_plural(destroyed[1], 'time')}; it destroyed you {_plural(destroyed[0], 'time')}.")
    lines.append("")
    lines.append(_tank_line(me, mine, obs, decision_ticks, True, None, collect))
    if not collect:
        lines.append(_eagle_line(obs, True))
    lines.append(_tank_line(them, theirs, obs, decision_ticks, False, ref, collect))
    if them is not None:
        for threat in them["threats"]:
            b = bullets.get(threat["bulletId"])
            if b is not None:
                shield = " Its shield will block it." if them["helmet"] > threat["ticks"] * FRAME_MS else ""
                lines.append(f"  Your bullet hits the opponent in {_turns(threat['ticks'], decision_ticks)} if it stays put.{shield}")
    if not collect:
        lines.append(_eagle_line(obs, False))
    else:
        lines += _power_up_lines(obs, me, them, ref, mine_routes, their_routes, decision_ticks, collect=True)

    spawn = mine.get("spawn")
    if me is None and spawn:
        lines += ["", "LINES OF FIRE FROM YOUR START POSITION (you reappear facing up):"]
        lines += [f"  {d:<5} -> {_lane_text(spawn['sight'][d], 'you')}" for d in DIRECTIONS]
    if me is not None:
        lines += ["", "LINES OF FIRE (what your bullet hits first if you face each way):"]
        for d in DIRECTIONS:
            marker = "  <- you face this way" if d == me["direction"] else ""
            lines.append(f"  {d:<5} -> {_lane_text(me['sight'][d], 'you', hit_by_turning(me, d))}{marker}")
    if them is not None:
        lines += ["", "THE OPPONENT'S LINES OF FIRE (what its bullet hits first if it faces each way):"]
        for d in DIRECTIONS:
            marker = "  <- it faces this way" if d == them["direction"] else ""
            lines.append(f"  {d:<5} -> {_lane_text(them['sight'][d], 'it', hit_by_turning(them, d, 'its'))}{marker}")

    if me is not None:
        lines += ["", f"DRIVING (how far you can drive each way, and where you would enter the opponent's line of fire within "
                      f"{ENEMY_FIRE_RANGE_PX // CELL} cells of it; a drive that ends inside it leaves you there, facing the way "
                      "you drove, until your next answer):"]
        for d in DIRECTIONS:
            view = me["drives"][d]
            if view["free"] < 0.5:
                lines.append(f"  {d:<5} -> blocked right in front of you")
                continue
            entry = next((line for line in view["lines"] if them is not None and line["tankId"] == them["id"]), None)
            if entry is None:
                what = "not into the opponent's line of fire"
            elif entry["enter"] < 0.5:
                what = f"you are IN the opponent's line of fire now (it faces {them['direction']})"
            else:
                stop = math.floor(entry["enter"] / CELL * 10) / 10
                what = (f"DANGER after {stop:.1f} cells: the opponent's line of fire (it faces {them['direction']}); "
                        f"stop at {stop:.1f} cells or less to stay out")
            lines.append(f"  {d:<5} -> {view['free'] / CELL:.1f} cells free; {what}")

        lines += ["", "WHERE TO SHOOT FROM (one straight drive, then turn to face the target; for where the tanks are now):"]
        shot = next(iter(me["shots"]), None) if them is not None else None
        if shot is not None:
            to = f"row {shot['y'] / CELL:.1f}" if shot["drive"] in ("up", "down") else f"col {shot['x'] / CELL:.1f}"
            line = (f"  The opponent: drive {shot['drive']} {shot['distance'] / CELL:.1f} cells to {to}, then face "
                    f"{shot['face']}: clear shot at {shot['shot'] / CELL:.1f} cells; about {_turns(shot['ticks'], decision_ticks)} "
                    "to get there.")
            line += (f" It faces that spot ({them['direction']}): be ready to shoot first." if them["id"] in shot["intoLineOf"]
                     else f" It faces {them['direction']}, not that spot.")
            if them["id"] in (shot.get("crosses") or []) and them["id"] not in shot["intoLineOf"]:
                line += " DANGER: on the way there you cross its line of fire."
            lines.append(line)
        elif them is not None:
            lines.append("  The opponent: no spot one straight drive away has a clear shot at it.")
        for s in [] if collect else (me.get("baseShots") or [])[:3]:
            to = f"row {s['y'] / CELL:.1f}" if s["drive"] in ("up", "down") else f"col {s['x'] / CELL:.1f}"
            cover = "a clear shot" if not s["bricks"] else f"{_plural(s['bricks'], 'brick layer')} in the way (about one shot each)"
            when = f"; {_hit_in(s['ticks'] + s['shootTicks'], decision_ticks)}" if v4 else ""
            line = (f"  The opponent's eagle: drive {s['drive']} {s['distance'] / CELL:.1f} cells to {to}, then face "
                    f"{s['face']}: {cover}, {s['shot'] / CELL:.1f} cells to the eagle; about {_turns(s['ticks'], decision_ticks)} "
                    f"to get there{when}.")
            if them is not None and them["id"] in s["intoLineOf"]:
                line += " That spot is in the opponent's line of fire."
            lines.append(line)
        if not collect and not me.get("baseShots"):
            lines.append("  The opponent's eagle: no spot one straight drive away has a line of fire to it.")
        route = _quicker_route(me, v4) if v3 else None
        if route is not None:
            lines.append("  The opponent's eagle, by a longer way: " + _base_route_text(route, decision_ticks, v4, v5))

    # DANGER: the opponent's bullets on course to hit you, the opponent facing you or your eagle.
    danger: list[str] = []
    if me is not None:
        for threat in me["threats"]:
            b = bullets.get(threat["bulletId"])
            if b is None:
                continue
            when = (f"this turn, in {_turns(threat['ticks'], decision_ticks)}" if threat["ticks"] <= decision_ticks
                    else f"in {_turns(threat['ticks'], decision_ticks)}")
            danger.append(f"  The opponent's bullet is coming at you from {COMING_FROM[b['direction']]} and hits you {when} "
                          "if you stay put.")
            if me["helmet"] > threat["ticks"] * FRAME_MS:
                danger.append("    Your shield will block it.")
                continue
            if threat["cancelledBy"] is not None:
                danger.append(f"    Your bullet flying {OPPOSITE[b['direction']]} is in the same lane and should meet it first, "
                              "cancelling both, unless something stops your bullet.")
            good, bad = _dodges(threat["dodges"], decision_ticks, threat["ticks"])
            toward = OPPOSITE[b["direction"]]
            if threat["canShootDown"]:
                good.insert(0, f"shoot it down (face {toward} and fire)")
            elif not threat["lineUp"]:
                bad.insert(0, "shooting it down (it is not in your gun's path)")
            elif ready_in is not None and ready_in + 1 < threat["ticks"]:
                # Holding fire shoots the moment the gun reloads, which is still before the hit.
                good.insert(0, f"shoot it down (face {toward} and fire: your gun reloads in {_turns(ready_in, decision_ticks)}, "
                               "before it hits)")
            else:
                bad.insert(0, "shooting it down (your gun can't fire before it hits)")
            danger.append("    Ways out: " + ("; ".join(good) if good else "none this turn") + ".")
            if bad:
                danger.append("    Not possible: " + "; ".join(bad) + ".")
    if them is not None:
        aim = them["aim"]
        if me is not None and aim["kind"] == "bot" and aim["bricks"] <= DANGER_BRICKS_TO_YOU:
            cover = "with a clear shot" if aim["bricks"] == 0 else f"with about {_plural(aim['bricks'], 'brick layer')} in between"
            # Frames its bullet needs to cover the gap, fired now (the reader's dodges below give their own frames).
            arrives = max(1, math.ceil(aim["distance"] / (PLAYER_BULLET_PX_PER_MS[them["level"]] * FRAME_MS) - 1e-9))
            its_gun = (f"Its gun is ready: a shot it fires now reaches you in about {_plural(arrives, 'frame')}."
                       if them["fireReady"] else "Its gun is not ready yet.")
            back = me["sight"][OPPOSITE[them["direction"]]]
            face = OPPOSITE[them["direction"]]
            if back["kind"] != "bot" or back["bricks"]:
                reply = "Your shot back would not hit it."
            elif ready_in is None:
                reply = f"Facing {face} would hit it, but your gun can't fire until your bullet in flight is gone."
            elif ready_in == 0:
                reply = f"Your shot back would hit it: face {face} and fire."
            else:
                reply = f"Your shot back would hit it: face {face} and fire (your gun reloads in {_turns(ready_in, decision_ticks)})."
            good, _ = _dodges(aim.get("dodges") or [], decision_ticks, None)
            out = ("To get out of its line: " + " or ".join(good) + ".") if good else "No sideways move out of its line is clear."
            cost = f" {hit_cost(me, True)}" if collect and obs["powerUps"] and me is not None else ""
            danger.append(f"  The opponent is facing you {cover}, {aim['distance'] / CELL:.1f} cells away. {its_gun} {reply} {out}{cost}")
        if me is not None:
            for d in DIRECTIONS:
                lane = them["sight"][d]
                if d != them["direction"] and lane["kind"] == "bot" and lane["bricks"] == 0:
                    danger.append(f"  The opponent could hit you by turning to face {d} (clear shot, {lane['distance'] / CELL:.1f} cells).")
        # Its ways to your eagle: by just turning (or facing it already), else the quickest spot one drive away.
        turning = [(d, them["sight"][d]) for d in sorted(DIRECTIONS, key=lambda d: d != them["direction"])
                   if them["sight"][d].get("base") == "yours" and them["sight"][d]["bricks"] <= DANGER_BRICKS_TO_EAGLE]
        for d, lane in turning:
            layers = "" if lane["bricks"] == 0 else f" after about {_plural(lane['bricks'], 'brick layer')}"
            how = "is aimed at your eagle" if d == them["direction"] else f"can aim at your eagle by turning to face {d}"
            when = hit_by_turning(them, d, "its")
            when = f"; {when}" if when else ""
            danger.append(f"  The opponent {how}: its bullets reach it{layers}, {lane['distance'] / CELL:.1f} cells away{when}.")
        spot = next(iter(them.get("baseShots") or []), None)
        if spot is not None and not turning:
            cover = "a clear shot" if not spot["bricks"] else f"{_plural(spot['bricks'], 'brick layer')} in the way"
            if v4:
                danger.append(f"  The opponent's spot one straight drive away from which its shot would hit your eagle soonest: "
                              f"drive {spot['drive']} {spot['distance'] / CELL:.1f} cells to {_pos(spot)}, then face {spot['face']} "
                              f"({cover}); about {_turns(spot['ticks'], decision_ticks)} to get there; "
                              f"{_hit_in(spot['ticks'] + spot['shootTicks'], decision_ticks, 'its')}.")
            else:
                danger.append(f"  The opponent's quickest spot one straight drive away to shoot at your eagle: drive {spot['drive']} "
                              f"{spot['distance'] / CELL:.1f} cells to {_pos(spot)}, then face {spot['face']} ({cover}); about "
                              f"{_turns(spot['ticks'], decision_ticks)}.")
        route = _quicker_route(them, v4) if v3 and not turning else None
        if route is not None:
            cover = "a clear shot" if not route["bricks"] else f"{_plural(route['bricks'], 'brick layer')} to shoot through"
            when = f"; {_hit_in(route['ticks'] + route['shootTicks'], decision_ticks, 'its')}" if v4 else ""
            danger.append(f"  The opponent's quickest way by any route to a spot from which it can shoot your eagle: about "
                          f"{_turns(route['ticks'], decision_ticks)} to get there ({_plural(len(route['legs']), 'drive')}), "
                          f"then {cover}{when}.")
    if me is None and spawn:
        for aim in spawn["aimedBy"]:
            cover = "clear shot" if aim["bricks"] == 0 else f"about {_plural(aim['bricks'], 'brick layer')} in between"
            danger.append(f"  The opponent is aimed at your start position ({aim['distance'] / CELL:.1f} cells, {cover}).")
    lines += ["", "DANGER:"] + (danger or ["  none right now"])

    lines += ["", "BULLETS:"]
    for b in obs["bullets"]:
        lines.append(f"  {_who_fired(b)} bullet at {_bullet_pos(b)}, flying {b['direction']}")
    if not obs["bullets"]:
        lines.append("  none")

    if not collect:
        lines += _power_up_lines(obs, me, them, ref, mine_routes, their_routes, decision_ticks)

    lines += ["", "MAP (rows down the left, cols across the top; positions rounded to whole cells):"] + _map_lines(obs, labels)
    lines += ["", "YOUR LAST TURNS:"] + ([f"  {t}" for t in memory.turns] or ["  (first turn)"])
    lines.append(f"YOUR PLAN FROM LAST TURN: {memory.plan or '(none yet)'}")
    lines += ["", "Choose your action for the next turn."]
    return "\n".join(lines)


def versus_outcome(before: dict[str, Any], after: dict[str, Any], move: str, fire: bool, events: list[dict[str, Any]],
                   cells: float | None = None, then_face: str | None = None, game: str = "duel") -> str:
    """What happened to the reader's tank during the step (views before and after; events as [the reader's, the
    opponent's]), for its short-term memory."""
    quiet = [{**e, "kills": {}, "score": 0} for e in events]
    text = describe_outcome(before, after, move, fire, {"events": quiet}, slot=0, cells=cells, then_face=then_face)
    if game == "collect":
        # describe_outcome speaks of a teammate's freezing bullet and of being destroyed: here it is the opponent's, and
        # a destroyed tank only goes back to its start.
        text = (text.replace("FROZEN by your teammate's bullet", "FROZEN by the opponent's bullet")
                .replace("YOUR BULLET HIT YOUR TEAMMATE and froze it", "YOUR BULLET HIT THE OPPONENT and froze it")
                .replace("YOU WERE DESTROYED", "YOU WERE HIT and sent back to your start"))
    parts = [] if text == "nothing" else [text]
    if events[1]["deaths"]:
        parts.append("YOUR BULLET SENT THE OPPONENT BACK TO ITS START" if game == "collect" else "YOUR BULLET DESTROYED THE OPPONENT")
    a = my_tank(after, 0)
    if game == "collect":
        took = (after.get("collected") or [0, 0])[0] - (before.get("collected") or [0, 0])[0]
        if took:
            parts.append(f"took {_plural(took, 'power-up')} (+{took})")
    elif events[0]["score"] and a is not None:
        gone = [p for p in before["powerUps"] if not any(q["x"] == p["x"] and q["y"] == p["y"] for q in after["powerUps"])]
        if gone:
            took = min(gone, key=lambda p: abs(p["x"] - a["x"]) + abs(p["y"] - a["y"]))
            parts.append(f"took the {took['name']} power-up")
    return "; ".join(parts) or "nothing"
