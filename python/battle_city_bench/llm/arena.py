"""The two new rules the user proposed on 2026-11-06, for up to seven AI players on one map (env arena.ts): the free-for-all
(every tank on its own) and one against two (a lone tank against a pair of teammates). In turn mode the game waits for
every answer; in real time it never waits, and each tank keeps its last order while its model thinks.

The rules text reuses the locked prompt's own sections on time, the map and the action, word for word where they still
apply. There is no HOW TO PLAY WELL section: the goal is stated and the hints describe the world, and the model decides how
to play. Every game fact comes from the engine: the numbers are the constants of prompt.py (EngineConstantsTest).

Prompt "arena-1", a draft: the user hasn't approved this text, and no model has read it.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import re
import sys
import threading
import time
from dataclasses import asdict
from pathlib import Path
from typing import Any

try:
    import tomllib
except ModuleNotFoundError:  # Python < 3.11
    import tomli as tomllib

from ..env import BattleCityEnv
from ..envfile import load_env_file
from .claude import Decision
from .config import _player
from .players import make_player, missing_key_message
from .prompt import (
    CELL,
    COMING_FROM,
    DIRECTIONS,
    ENEMY_FIRE_RANGE_PX,
    FRAME_MS,
    FREEZE_S,
    MAP_CELLS,
    MOVES,
    OPPOSITE,
    PLAYER_BULLET_LIMIT,
    PLAYER_BULLET_PX_PER_MS,
    PLAYER_RELOAD_MS,
    SPEED_PX_PER_MS,
    Labels,
    Memory,
    _bullet_pos,
    _dodge_text,
    _drive_lines,
    _gun_ready_in,
    _gun_text,
    _lane_text,
    _plural,
    _pos,
    _relative,
    _render_map,
    _shot_lines,
    _turns,
    build_rules,
    cells_per_turn,
    describe_outcome,
    my_tank,
    order_text,
    to_env_action,
)
from .pricing import answer_cost
from .realtime import CLOCK_EVERY_TICKS, INITIAL_LATENCY_S, LATE_WAIT_S, RELEASE, _cells_to_go, _Live, _no_events
from .seats import MAX_CONSECUTIVE_INVALID, Seat, ask, cost_field, known_cost, state_of, total_cost
from .sweep import REPO, _seat

def _lives(n: int) -> str:
    return "1 spare life" if n == 1 else f"{n} spare lives"


ARENA_PROMPT_VERSION = "arena-1"
ARENA_GAMES = ("free-for-all", "one-against-two")
LIVES = 3
# A seat whose API calls fail this many times running gets no more questions, and its tank stands still.
API_ERRORS_TO_RETIRE = 3


def arena_options(game: str, n: int, lone_side: int = 0, lives: int = LIVES, views: bool = True, lone_slot: int = 0) -> dict[str, Any]:
    """The environment's options for a game. In one against two, the tank in lone_slot is alone, on side lone_side (0 = the bottom).
    The players turn along the tank numbers from game to game (arena_sweep), so the environment's own start rotation stays 0."""
    if game == "free-for-all":
        return {"teams": list(range(n)), "lives": lives, "views": views}
    if game == "one-against-two":
        if n != 3:
            raise ValueError("one against two has 3 players: one alone and a pair")
        teams = [1 - lone_side] * 3
        teams[lone_slot] = lone_side
        return {"teams": teams, "starts": "sides", "respawn": "start", "eagles": False, "lives": lives, "views": views}
    raise ValueError(f"unknown arena game {game!r}; use {', '.join(ARENA_GAMES)}")


def _section(text: str, start: str, end: str) -> str:
    """The lines of `text` from the heading `start` up to the heading `end`."""
    if text.count(f"\n{start}\n") != 1 or text.count(f"\n{end}\n") != 1:
        raise ValueError(f"the rules no longer have one {start!r} and one {end!r}")
    return text[text.index(f"\n{start}\n") + 1: text.index(f"\n{end}\n")].rstrip()


def _edit(text: str, edits: tuple[tuple[str, str], ...]) -> str:
    """Every edit must apply exactly once, so a change to the locked text can't slip through unnoticed."""
    for old, new in edits:
        if text.count(old) != 1:
            raise ValueError(f"an arena edit doesn't apply exactly once: {old[:60]!r}")
        text = text.replace(old, new)
    return text


def _drop(text: str, *prefixes: str) -> str:
    lines = text.split("\n")
    for prefix in prefixes:
        hits = [i for i, line in enumerate(lines) if line.startswith(prefix)]
        if len(hits) != 1:
            raise ValueError(f"the arena rules expect one line starting {prefix!r}, found {len(hits)}")
        del lines[hits[0]]
    return "\n".join(lines)


def build_arena_rules(game: str, n: int, decision_ticks: int, max_seconds: float, realtime: bool, speed: float = 1.0, lives: int = LIVES) -> str:
    """The system prompt for one player. The rules are the same for every player in a game."""
    if game not in ARENA_GAMES:
        raise ValueError(f"unknown arena game {game!r}")
    base = build_rules(decision_ticks, realtime=realtime, speed=speed, while_thinking="hold")
    spare = lives - 1
    asleep = "" if realtime else " You are not asked for an answer while you are destroyed, unless you reappear within the turn."
    destroyed = ("- While you are destroyed your action has no effect. If you reappear during a turn, a drive or firing you chose starts working at that moment "
                 f"(a distance counts from where you reappear); a turn in place you chose does not happen.{asleep}")
    if game == "free-for-all":
        intro = (f"You are playing a free-for-all in Battle City, the 1985 NES tank game: {n} tanks on one map, each on its own, "
                 "each driven by a different AI player. There are no computer-driven enemy tanks and no eagle to defend.")
        rules = [
            "THE GAME",
            "- Your score is the number of times you destroy another tank. When the game ends, the players are ranked by score; a tie goes to whoever was destroyed fewer times.",
            f"- The game lasts at most {max_seconds:.0f} s of game time (shown each turn). It ends sooner if only one player has tanks left.",
            f"- You start at a random open spot, as does everyone else, with {_lives(spare)} besides the tank you play.",
            "- Your bullet destroys any other tank unless it has a shield, and any other tank's bullet destroys yours. Your own bullets can't hit you.",
            "- When destroyed, you reappear at a random open spot after about 1.2 s if you have a spare life, with a shield for about 2 s. The spot is chosen away from the other tanks and out of their straight lines when the map has room. Reappearing uses up that spare life. While shielded, bullets cannot hurt you, and your tank still stops them. The same goes for every other tank.",
            "- With no spare lives left, you are out for the rest of the game, and your score stands.",
            destroyed,
            "- Tanks block each other: you can't drive through another tank, and your tank stops its bullets. Bullets from two tanks cancel each other when they meet.",
            "- Every tank is the same as yours: type \"basic\", the same speeds and the same rules, and one hit destroys it. There are no power-ups. What you are told calls every other tank an \"enemy\", with its number.",
            "- The other tanks are driven by other AI players. Each gets these same rules and the same kind of information each turn, for its own tank. You cannot talk to them or see their plans.",
        ]
    else:
        intro = ("You are playing a team battle in Battle City, the 1985 NES tank game: one tank against two, on one map that is the "
                 "same from both sides. Each tank is driven by a different AI player. There are no computer-driven enemy tanks and no eagles.")
        rules = [
            "THE GAME",
            "- Each turn says which tanks are on your side. One side is a lone tank; the other is a pair of teammates.",
            f"- Your side wins as soon as the other side has no tanks left. The game lasts at most {max_seconds:.0f} s of game time (shown each turn). If time runs out, the side that destroyed more tanks wins; if they destroyed the same number, the game is a draw.",
            f"- Each tank has {_lives(spare)} besides the one in play. A teammate's spare lives can't be borrowed.",
            "- A bullet from the other side destroys your tank unless it has a shield, and your bullet destroys its tanks the same way. Your own bullets can't hit you.",
            f"- A teammate's bullet doesn't destroy you: it freezes your tank for {FREEZE_S:g} s, and yours freezes it. A frozen tank can't drive; it can still turn and fire (on ice it can't turn either). A shield also blocks a teammate's bullet.",
            "- When destroyed, you reappear at your own start position after about 1.2 s if you have a spare life, with a shield for about 2 s. Reappearing uses up that spare life. While shielded, bullets cannot hurt you, and your tank still stops them. The same goes for every other tank.",
            "- With no spare lives left, you are out for the rest of the game.",
            destroyed,
            "- Tanks block each other: you can't drive through another tank, and your tank stops its bullets. Bullets from two tanks cancel each other when they meet.",
            "- Every tank is the same as yours: type \"basic\", the same speeds and the same rules, and one hit destroys it. There are no power-ups. What you are told calls a tank of the other side an \"enemy\", with its number.",
            "- The other tanks are driven by other AI players, your teammate too. Each gets these same rules and the same kind of information each turn, for its own tank. You cannot talk to them or see their plans.",
        ]
    if realtime:
        clock = _drop(_section(base, "HOW TIME WORKS (REAL TIME)", "WINNING AND LOSING"), "- The stage has a time limit")
        clock = _edit(clock, (
            ("While you think, enemies and bullets keep moving.", "While you think, the other tanks and all bullets keep moving."),
            ("Each turn says how far enemies and bullets can move before your answer takes effect.", "Each turn says how far tanks and bullets can move before your answer takes effect."),
            (f" ({cells_per_turn(PLAYER_BULLET_PX_PER_MS['fast'], 60):.1f} once you have a star)", ""),
            (" So give orders that stay good while you think.", ""),
        ))
    else:
        clock = _drop(_section(base, "HOW TURNS WORK", "WINNING AND LOSING"), "- The stage has a time limit")
        clock = _edit(clock, (
            ("The game is paused while you decide.", "The game is paused while every player decides. You all answer for the same moment, without seeing each other's answers."),
            ("and you get the next state.", "while the other players' actions play at the same time, and you get the next state."),
            (f" ({cells_per_turn(PLAYER_BULLET_PX_PER_MS['fast'], decision_ticks):.1f} once you have a star)", ""),
            (" Enemy speeds are listed below.", " Every other tank drives and fires at these same speeds."),
        ))
    the_map = _drop(_section(base, "THE MAP AND POSITIONS", "YOUR ACTION"), "- The eagle (2 x 2 cells; each turn says where)")
    the_map = _edit(the_map, (
        (", E eagle (X once destroyed), ? power-up (drawn only where nothing solid lies under it), o tank appearing,", ", o tank appearing,"),
        ("Tanks are drawn as their label plus a facing arrow (^ v < >) in the top-right cell: \"1^\" over \"11\" is you facing up, \"C<\" over \"CC\" is enemy C facing left. Enemies are lettered A, B, C... in the order they appear; a letter always means the same tank.",
         "Tanks are drawn as their number plus a facing arrow (^ v < >) in the top-right cell: \"3^\" over \"33\" is tank 3 facing up. A number always means the same player, also after it reappears."),
        ("- steel: stops tanks and bullets. Only a tank with 3 stars can shoot through it.", "- steel: stops tanks and bullets. No bullet here can break it."),
    ))
    action = _edit(_section(base, "YOUR ACTION", "ENEMIES (each hit removes 1 hp)"), (
        (f" ({PLAYER_RELOAD_MS['fast']} ms once you have a star). With 2 or more stars you can have {PLAYER_BULLET_LIMIT['power']} bullets in flight.", ", and you can have one bullet in flight."),
    ))
    told = [
        "WHAT YOU ARE TOLD EACH TURN",
        "- RIGHT NOW, at the top: a bullet that hits you this turn, an enemy facing you with a clear shot, the clear shots you have by just turning, whether you are frozen, and whether your gun can fire.",
        "- THE SCORE: every tank's kills and times destroyed, and which is yours.",
        "- Your tank, and every other tank, with positions, spare lives, where they are relative to you, which way they face, and what a bullet from their gun would hit first.",
        "- LINES OF FIRE: what a bullet from your gun would hit first if you faced each direction, computed by the game engine. Distances are from the front of your tank, and directions that need a 90-degree turn are measured from where the turn's snap would put you. Trust this over your own reading of the map.",
        "- DRIVING: for each direction, how far you can drive before brick, steel, water or the map edge stops you (other tanks are not counted), and up to 3 lines of fire of other tanks you would enter on the way, for where they are and face now. A line of fire runs from a tank's gun to the first brick, steel or map edge.",
        "- WHERE TO SHOOT FROM: for up to 4 enemies, the quickest spot one straight drive away from which, after turning to face it, your first hit is that tank, computed by the game engine for where the tanks are now. Drive there and turn in one answer: \"cells\" set to that distance and \"then_face\" to the way to face, with \"fire\": true; stopping within half a cell of the spot is enough, because the turn snaps you onto it. Spots you can shoot from by just turning are in LINES OF FIRE.",
        "- DANGER: bullets that will hit you if you stay where you are, with the ways out (shoot it down, or which sideways moves are clear and fast enough), marked when another tank is in the bullet's way now; and enemies facing you, with the sideways moves out of their line. These count your own freeze.",
        "- Your last few turns with what happened, and the plan you wrote last turn.",
    ]
    answer = (
        "YOUR ANSWER\n"
        'Reply with a JSON object: {"plan": "...", "move": "...", "fire": true or false, "cells": a number or null, "then_face": "up", "down", "left", "right" or null}.\n'
        "- plan: what you are doing and why, in at most two short sentences. It is shown to you next turn and is your only memory between turns."
    )
    return "\n\n".join([intro, clock, "\n".join(rules), the_map, action, "\n".join(told), answer])


class _SlotLabels(Labels):
    """Every tank by its player's number, which stays the same after it reappears."""

    def of(self, tank: dict[str, Any]) -> str:
        return str(tank["player"] + 1)


def realtime_note_arena(latency_frames: list[int], speed: float, doing: str) -> tuple[str, int]:
    """The line under the TURN header in real time (realtime.realtime_note, with one speed for every tank)."""
    fps = 60 * speed
    if latency_frames:
        frames = max(1, round(sum(latency_frames) / len(latency_frames)))
        measured = f"Your recent answers took about {frames / fps:.1f} s of real time"
    else:
        frames = max(1, round(INITIAL_LATENCY_S * fps))
        measured = f"This is your first answer; assume it takes about {INITIAL_LATENCY_S:.0f} s of real time"
    cells = frames * SPEED_PX_PER_MS["player"] * FRAME_MS / CELL
    drive = f"{cells:.1f} cells" if cells < MAP_CELLS else "across the whole map"
    bullet = frames * PLAYER_BULLET_PX_PER_MS["basic"] * FRAME_MS / CELL
    flown = f"a bullet can have flown {bullet:.1f} cells" if bullet < MAP_CELLS else "every bullet now in flight will have landed"
    return (f"REAL TIME: the game keeps running while you think. {measured}, so the game will be about {frames} frames "
            f"({frames / 60:.1f} s of game time) further on when your answer takes effect. That is how long 'a turn' is below. "
            f"By then another tank can have driven up to {drive}, and {flown}. Everything below is as of now. "
            f"Right now your tank is doing: {doing}."), frames


def _aim_text(aim: dict[str, Any], me: dict[str, Any] | None, tanks: dict[int, dict[str, Any]], labels: Labels) -> str:
    """What another tank's bullet would hit first (the observation's aim, for a tank of any side)."""
    d = aim["distance"] / CELL
    if aim["kind"] in ("bot", "player"):
        t = tanks.get(aim["tankId"])
        name = "a tank" if t is None else "you" if me is not None and t["id"] == me["id"] else f"tank {labels.of(t)}"
        if not aim["bricks"]:
            return f"{name} at {d:.1f} cells"
        return f"brick at {(aim.get('brickDistance') or 0) / CELL:.1f} cells, {name} behind it at {d:.1f} cells"
    if aim["bricks"]:
        return f"brick at {(aim.get('brickDistance') or 0) / CELL:.1f} cells"
    return {"steel": "steel", "edge": "the map edge"}[aim["kind"]] + f" at {d:.1f} cells"


def _aimed_at_me(t: dict[str, Any], me: dict[str, Any] | None) -> bool:
    """Is this tank of another side facing me with nothing in between? (arena.ts: its enemies count as kind "bot" in its aim.)"""
    aim = t.get("aim")
    return me is not None and aim is not None and aim["kind"] == "bot" and aim["tankId"] == me["id"] and aim["bricks"] == 0


def _you_line(view: dict[str, Any], me: dict[str, Any] | None, slot: int, game: str, decision_ticks: int) -> str:
    player = view["players"][slot]
    lives = player["lives"]
    who = f"YOU (tank {slot + 1})"
    if me is None:
        spawn = player.get("spawn") or {}
        if player["state"] == "respawning" and lives > 0:
            due = spawn.get("reappearIn")
            when = f"in {_turns(due / FRAME_MS, decision_ticks)}" if due is not None else "soon"
            where = "at a random open spot" if game == "free-for-all" else f"at your start position, {_pos(spawn)},"
            using = "your last spare life" if lives == 1 else f"one of your {_lives(lives)}"
            return f"{who}: DESTROYED. You reappear {where} {when}, using up {using}."
        if player["state"] == "spawning":
            return f"{who}: reappearing at {_pos(spawn)} right now (spawn animation). Spare lives {lives}."
        return f"{who}: DESTROYED with no spare lives left; you will not reappear."
    own = [b for b in view["bullets"] if b["tankId"] == me["id"]]
    if me["fireReady"]:
        gun = "gun ready"
    elif me["cooldown"] > 0 and not own:
        gun = f"reloading, ready in {_turns(me['cooldown'] / FRAME_MS, decision_ticks)}"
    else:
        gun = "can't fire until your bullet in flight is gone"
    extras = ""
    if me["helmet"] > 0:
        extras += f", shield for {_turns(me['helmet'] / FRAME_MS, decision_ticks)}"
    if me["frozen"] > 0:
        extras += f", FROZEN by teammate fire for {_turns(me['frozen'] / FRAME_MS, decision_ticks)}"
    return f"{who}: {_pos(me)}, facing {me['direction']} - {gun}{extras} - spare lives {lives}"


def _other_line(view: dict[str, Any], i: int, me: dict[str, Any] | None, game: str, teams: list[int], slot: int,
                tanks: dict[int, dict[str, Any]], labels: Labels, decision_ticks: int) -> str:
    player = view["players"][i]
    lives = player["lives"]
    who = f"Tank {i + 1}" + (" (your teammate)" if game == "one-against-two" and teams[i] == teams[slot] else "")
    t = my_tank(view, i)
    if t is None:
        spawn = player.get("spawn") or {}
        if player["state"] == "respawning" and lives > 0:
            due = spawn.get("reappearIn")
            when = f"in {_turns(due / FRAME_MS, decision_ticks)}" if due is not None else "soon"
            where = "at a random open spot" if game == "free-for-all" else f"at {_pos(spawn)}"
            return f"  {who}: destroyed; reappears {where} {when}. Spare lives {lives}."
        if player["state"] == "spawning":
            return f"  {who}: reappearing at {_pos(spawn)} right now. Spare lives {lives}."
        return f"  {who}: destroyed with no spare lives left; out of the game."
    if t["frozen"] > 0:
        doing = f"FROZEN for {_turns(t['frozen'] / FRAME_MS, decision_ticks)}"
    elif t["moving"]:
        doing = f"driving {t['direction']}"
    else:
        doing = "standing still"
    shield = f", shield for {_turns(t['helmet'] / FRAME_MS, decision_ticks)}" if t["helmet"] > 0 else ""
    aim = t.get("aim")
    fires = f" Its bullet would hit first: {_aim_text(aim, me, tanks, labels)}." if aim else ""
    return f"  {who}: {_pos(t)}, facing {t['direction']}, {doing}{shield} - spare lives {lives}{_relative(t, me)}.{fires}"


def render_arena_turn(
    view: dict[str, Any], slot: int, turn: int, memory: Memory, decision_ticks: int, max_seconds: float, game: str,
    realtime_note: str | None = None, lookahead: bool = False,
) -> str:
    """One turn for the player in `slot`, from its view of the game (env arena.ts arenaView). lookahead (real time): the
    answer acts about decision_ticks frames from now, as in prompt.render_turn."""
    labels = _SlotLabels()
    arena = view["arena"]
    teams = arena["teams"]
    me = my_tank(view, slot)
    tanks = {t["id"]: t for t in view["tanks"]}
    bullets = {b["id"]: b for b in view["bullets"]}
    ready_in = _gun_ready_in(view, me) if me is not None else None
    hostile = sorted((t for t in view["tanks"] if teams[t["player"]] != teams[slot]), key=lambda t: t["player"])

    urgent: list[str] = []
    danger: list[str] = []
    shooters: set[int] = set()
    if me is not None:
        # While frozen the tank can't drive, so every sideways move starts when the freeze ends.
        thaw = math.ceil(me["frozen"] / FRAME_MS)
        if thaw:
            urgent.append(f"You are FROZEN for {_turns(thaw, decision_ticks)}: you can't drive until then, but you can fire.")
            danger.append(f"  You are FROZEN for {_turns(thaw, decision_ticks)}: the times of the sideways moves below count that.")
        after_thaw = lambda moves: [{**d, "ticks": d["ticks"] + thaw} for d in moves]
        for threat in me["threats"]:
            b = bullets.get(threat["bulletId"])
            if b is None:
                continue
            owner = tanks.get(b["tankId"])
            if owner is not None:
                shooters.add(owner["id"])
            who = f"Enemy {labels.of(owner)}'s bullet" if owner else "An enemy bullet"
            blocker = tanks.get(threat.get("inWay"))
            if threat["ticks"] <= decision_ticks and me["helmet"] <= threat["ticks"] * FRAME_MS and threat["cancelledBy"] is None and blocker is None:
                urgent.append(
                    f"{who} hits you in {_turns(threat['ticks'], decision_ticks)} if you stay put, before your answer takes effect: only the order your tank is carrying out now can change that."
                    if lookahead else f"{who} hits you in {_turns(threat['ticks'], decision_ticks)} if you stay put: DANGER gives the ways out.")
            when = f"this turn, in {_turns(threat['ticks'], decision_ticks)}" if threat["ticks"] <= decision_ticks else f"in {_turns(threat['ticks'], decision_ticks)}"
            in_way = f" Tank {labels.of(blocker)} is in its way now, and stops it unless it moves." if blocker else ""
            danger.append(f"  {who} is coming at you from {COMING_FROM[b['direction']]} and hits you {when} if you stay put.{in_way}")
            if me["helmet"] > threat["ticks"] * FRAME_MS:
                danger.append("    Your shield will block it.")
                continue
            meets = bullets.get(threat["cancelledBy"])
            if meets is not None:
                whose = "Your bullet" if meets["tankId"] == me["id"] else f"Tank {labels.of(tanks[meets['tankId']])}'s bullet" if meets["tankId"] in tanks else "A bullet"
                danger.append(f"    {whose} flying {OPPOSITE[b['direction']]} is in the same lane and should meet it first, cancelling both, unless something stops that bullet.")
            if lookahead and threat["ticks"] <= decision_ticks:
                danger.append(f"    That is before your answer takes effect (in about {_plural(decision_ticks, 'frame')}): only the order your tank is carrying out now can change it.")
                continue
            deadline = threat["ticks"] - decision_ticks if lookahead else threat["ticks"]
            good, bad = _dodge_text(after_thaw(threat["dodges"]), decision_ticks, deadline, tanks, labels)
            toward = OPPOSITE[b["direction"]]
            if lookahead:
                if not threat["lineUp"]:
                    bad.insert(0, "shooting it down (it is not in your gun's path)")
                elif ready_in is None:
                    bad.insert(0, "shooting it down, unless your bullet in flight lands first")
                elif max(ready_in, decision_ticks) + 1 < threat["ticks"]:
                    good.insert(0, f"shoot it down (face {toward} and fire)")
                else:
                    bad.insert(0, "shooting it down (your gun can't fire before it hits)")
            elif threat["canShootDown"]:
                good.insert(0, f"shoot it down (face {toward} and fire)")
            elif not threat["lineUp"]:
                bad.insert(0, "shooting it down (it is not in your gun's path)")
            elif ready_in is None:
                bad.insert(0, "shooting it down, unless your bullet in flight lands first")
            elif ready_in + 1 < threat["ticks"]:
                good.insert(0, f"shoot it down (face {toward} and fire: your gun reloads in {_turns(ready_in, decision_ticks)}, before it hits)")
            else:
                bad.insert(0, "shooting it down (your gun can't fire before it hits)")
            lead = "Ways out once your answer takes effect" if lookahead else "Ways out"
            danger.append(f"    {lead}: " + ("; ".join(good) if good else "none this turn") + ".")
            if bad:
                danger.append("    Not possible: " + "; ".join(bad) + ".")
            if not good:
                # The bullet is faster than any tank, so driving away only postpones the hit.
                speed = b["speed"] * FRAME_MS
                later = threat["ticks"] * speed / max(speed - SPEED_PX_PER_MS["player"] * FRAME_MS, 0.1)
                danger.append(f"    Driving straight away from it (move {b['direction']}) only delays the hit, to about {_turns(later, decision_ticks)} if nothing stops you.")
        for t in hostile:
            if not _aimed_at_me(t, me) or t["id"] in shooters:
                continue
            aim = t["aim"]
            text = f"Enemy {labels.of(t)} is facing you with a clear shot, {aim['distance'] / CELL:.1f} cells away."
            if me["helmet"] > 0:
                urgent.append(f"{text} Your shield lasts {_turns(me['helmet'] / FRAME_MS, decision_ticks)}.")
            else:
                urgent.append(f"{text} DANGER gives the ways out of its line.")
            danger.append(f"  {text}")
            good, bad = _dodge_text(after_thaw(aim.get("dodges") or []), decision_ticks, None, tanks, labels)
            if good:
                danger.append("    Sideways out of its line: " + "; ".join(good) + ".")
            if bad:
                danger.append("    Not possible: " + "; ".join(bad) + ".")
        for d in DIRECTIONS:
            lane = me["sight"][d]
            target = tanks.get(lane["tankId"]) if lane["kind"] == "bot" and not lane["bricks"] else None
            if target is None:
                continue
            how = "you face it now" if d == me["direction"] else f"you would face {d}"
            text = f"You have a clear shot at enemy {labels.of(target)}, {lane['distance'] / CELL:.1f} cells away ({how})."
            flight = lane["distance"] / (PLAYER_BULLET_PX_PER_MS["basic"] * FRAME_MS)
            if target["helmet"] / FRAME_MS > flight:
                text += f" Its shield lasts {_turns(target['helmet'] / FRAME_MS, decision_ticks)}, and a bullet takes {_turns(flight, decision_ticks)} to get there."
            urgent.append(text)
        if urgent:
            urgent.append(f"Your gun: {_gun_text(ready_in, decision_ticks)}.")

    lines = [f"TURN {turn} - game time {view['tick'] / 60:.1f} s of at most {max_seconds:.0f} s - map {view['stage']} - you are tank {slot + 1}"]
    if realtime_note:
        lines.append(realtime_note)
    if game == "one-against-two":
        mates = [i + 1 for i, team in enumerate(teams) if team == teams[slot] and i != slot]
        foes = [i + 1 for i, team in enumerate(teams) if team != teams[slot]]
        side = f"Your teammate is tank {mates[0]}" if mates else "You are on your own"
        other = f"tanks {foes[0]} and {foes[1]}" if len(foes) == 2 else f"tank {foes[0]}"
        lines.append(f"{side}; the other side is {other}.")
    lines.append("")
    if urgent:
        lines += ["RIGHT NOW (most urgent first; the details are below):"] + [f"  - {item}" for item in urgent]
    elif me is None:
        lines.append("RIGHT NOW: your tank is destroyed; your action has no effect until it reappears.")
    else:
        lines.append("RIGHT NOW: nothing urgent. No enemy bullet is about to hit you, and no enemy faces you with a clear shot.")
    lines += ["", "THE SCORE:"]
    for i, row in enumerate(arena["kills"]):
        tag = " (you)" if i == slot else " (your teammate)" if game == "one-against-two" and teams[i] == teams[slot] else ""
        lines.append(f"  Tank {i + 1}{tag}: {_plural(sum(row), 'kill')}, destroyed {_plural(arena['deaths'][i], 'time')}")
    lines += ["", _you_line(view, me, slot, game, decision_ticks), "", "OTHER TANKS:"]
    lines += [_other_line(view, i, me, game, teams, slot, tanks, labels, decision_ticks) for i in range(len(teams)) if i != slot]
    if me is not None:
        lines += ["", "LINES OF FIRE (what your bullet hits first if you face each way):"]
        for d in DIRECTIONS:
            marker = "  <- you face this way" if d == me["direction"] else ""
            lane = _lane_text(me["sight"][d], tanks, labels).replace("YOUR TEAMMATE (don't shoot: a hit", "YOUR TEAMMATE (a hit")
            lines.append(f"  {d:<5} -> {lane}{marker}")
        drive = _drive_lines(me, tanks, labels)
        drive[1] = ("DRIVING (how far you can drive each way, and where you would enter an enemy's line of fire; a drive that ends inside one "
                    "leaves you there, facing the way you drove, until your next answer):")
        lines += drive
        shots = [line.replace(": be ready to shoot first.", ".") for line in _shot_lines(view, me, tanks, labels, decision_ticks)]
        if thaw:
            shots[1] = f"{shots[1]} You are frozen: add {_turns(thaw, decision_ticks)} to the times."
        lines += shots
    lines += ["", "DANGER:"]
    lines += danger or ["  none right now"]
    lines += ["", "BULLETS:"]
    for b in view["bullets"]:
        owner = tanks.get(b["tankId"])
        who = "yours" if owner is not None and owner["player"] == slot else f"tank {labels.of(owner)}'s" if owner else "from a tank now destroyed"
        lines.append(f"  {_bullet_pos(b)}, flying {b['direction']} ({who})")
    if not view["bullets"]:
        lines.append("  none")
    lines += ["", "MAP (rows down the left, cols across the top; positions rounded to whole cells):"]
    lines += _render_map(view, labels)
    lines += ["", "YOUR LAST TURNS:"]
    lines += [f"  {x}" for x in memory.turns] or ["  (first turn)"]
    lines.append(f"YOUR PLAN FROM LAST TURN: {memory.plan or '(none yet)'}")
    lines += ["", "Choose your action for the next turn."]
    return "\n".join(lines)


def _no_shot_reason(before: dict[str, Any], after: dict[str, Any], slot: int, cells: float | None, then_face: str | None, destroyed: bool) -> str:
    """Why a tank told to fire didn't, only when the state shows it. prompt.describe_outcome looks at the start of the turn alone,
    which is wrong for a long turn: a 300 ms reload can't block 2 s."""
    if destroyed:
        return "did not fire"
    a, b = my_tank(before, slot), my_tank(after, slot)
    if then_face and cells is not None and b is not None and b["direction"] != then_face:
        return "did not fire (with \"then_face\", fire waits for the turn at the end of the drive, which hasn't happened yet)"
    if a is not None and a["cooldown"] / FRAME_MS >= after["tick"] - before["tick"]:
        return "did not fire (your gun was reloading)"
    if a is not None and {x["id"] for x in before["bullets"] if x["tankId"] == a["id"]} & {x["id"] for x in after["bullets"]}:
        return "did not fire (your previous bullet was still flying)"
    return "did not fire"


def arena_outcome(before: dict[str, Any], after: dict[str, Any], move: str, fire: bool, info: dict[str, Any], slot: int,
                  cells: float | None, then_face: str | None) -> str:
    """prompt.describe_outcome, in this game's terms: no points, a restart anywhere, kills by tank and frozen teammates by tank, and
    a reason for not firing that fits a long turn."""
    text = describe_outcome(before, after, move, fire, info, slot=slot, cells=cells, then_face=then_face)
    b = my_tank(after, slot)
    if b is not None:
        text = text.replace("you reappeared at your start position", f"you reappeared; you are now at {_pos(b)}")
    parts = [part for part in text.split("; ") if not re.fullmatch(r"destroyed \d+ enem(y|ies) \(\+\d+ points\)|\+\d+ points", part)]
    parts = [_no_shot_reason(before, after, slot, cells, then_face, "YOU WERE DESTROYED" in parts) if part.startswith("did not fire") else part for part in parts]
    was, now = before["arena"], after["arena"]
    for i, (old, new) in enumerate(zip(was["kills"][slot], now["kills"][slot])):
        if new > old:
            parts.append(f"YOU DESTROYED TANK {i + 1}" + (f" ({new - old} times)" if new - old > 1 else ""))
    if now["freezes"][slot] > was["freezes"][slot]:
        parts.append("YOUR BULLET HIT YOUR TEAMMATE and froze it")
    return "; ".join(parts) or "nothing"


class _Book:
    """What a Seat doesn't count: failed API calls, and which seats get no more questions. A passing API error costs that seat one
    answer, and the game plays on. If a seat's calls keep failing, the game ends: it wouldn't count, so it shouldn't cost more
    (a fault, as in sweep.py). A seat that keeps giving unusable replies gets no more questions, the others play on, and the
    game counts: that's its own play."""

    def __init__(self, seats: list[Seat], write: Any) -> None:
        self.seats, self.write = seats, write
        self.errors = {s.slot: 0 for s in seats}
        self.streak = {s.slot: 0 for s in seats}
        self.retired: dict[int, str] = {}
        self.last_error: str | None = None

    def api_error(self, seat: Seat, turn: int, tick: int, error: Exception) -> None:
        self.last_error = f"{seat.name}: {type(error).__name__}: {error}"
        self.write({"type": "error", "player": seat.slot, "turn": turn, "tick": tick, "error": self.last_error})
        self.errors[seat.slot] += 1
        self.streak[seat.slot] += 1
        if self.streak[seat.slot] >= API_ERRORS_TO_RETIRE:
            self.retired[seat.slot] = "api_errors"

    def answered(self, seat: Seat) -> None:
        self.streak[seat.slot] = 0
        if seat.invalid_streak >= MAX_CONSECUTIVE_INVALID:
            self.retired[seat.slot] = "unusable_replies"

    def verdict(self, obs: dict[str, Any]) -> str | None:
        """Ends the game when a seat's API calls keep failing, or when nobody is left to ask."""
        if "api_errors" in self.retired.values():
            return "error"
        if self.retired and all(s.slot in self.retired or _out(obs, s.slot) for s in self.seats):
            return "invalid"
        return None


def game_summary(seats: list[Seat], obs: dict[str, Any], book: _Book, **fields: Any) -> dict[str, Any]:
    arena = obs["arena"]
    rows = []
    for seat in seats:
        rows.append({"slot": seat.slot, "team": arena["teams"][seat.slot], "kills_total": sum(arena["kills"][seat.slot]), "deaths_total": arena["deaths"][seat.slot],
                     "killed": arena["kills"][seat.slot], "spare_lives": obs["players"][seat.slot]["lives"], "api_errors": book.errors[seat.slot],
                     "retired": book.retired.get(seat.slot), **seat.summary(obs)})
    order = sorted(rows, key=lambda r: (-r["kills_total"], r["deaths_total"]))
    place = {}
    for rank, r in enumerate(order, 1):
        same = [o for o in order[: rank - 1] if (o["kills_total"], o["deaths_total"]) == (r["kills_total"], r["deaths_total"])]
        place[r["slot"]] = place[same[0]["slot"]] if same else rank
    for r in rows:
        r["place"] = place[r["slot"]]
    total = total_cost(seats)
    return {"type": "summary", **fields, "seats": rows, "arena": arena, "total_cost_usd": None if total is None else round(total, 6)}


def side_winner(obs: dict[str, Any], result: str | None) -> int | None:
    """One against two: the winning team. None for a draw, and for a game a fault ended, which has no winner."""
    if result in ("team0", "team1"):
        return int(result[-1])
    if result != "timeout":
        return None
    arena = obs["arena"]
    totals = {0: 0, 1: 0}
    for i, team in enumerate(arena["teams"]):
        totals[team] += sum(arena["kills"][i])
    return None if totals[0] == totals[1] else max(totals, key=totals.get)


def run_arena_episode(
    models: list[Any], *, game: str, stage: str, seed: int, mode: str = "realtime", lone_side: int = 0, lone_slot: int = 0,
    decision_ticks: int = 30, speed: float = 1.0, max_seconds: float = 60, lives: int = LIVES, log_path: Path | None = None,
    log_prompts: bool = True, max_cost_usd: float | None = None, config: dict[str, Any] | None = None, stop: threading.Event | None = None,
) -> dict[str, Any]:
    """Play one arena game with one model per slot and return the summary. Every record is appended to log_path as a JSON line."""
    if mode not in ("turn", "realtime"):
        raise ValueError('mode must be "turn" or "realtime"')
    realtime = mode == "realtime"
    n = len(models)
    options = arena_options(game, n, lone_side, lives, lone_slot=lone_slot)
    rules = build_arena_rules(game, n, decision_ticks, max_seconds, realtime, speed, lives)
    seats = [Seat(slot, model, rules) for slot, model in enumerate(models)]
    log = log_path.open("w", encoding="utf-8") if log_path else None

    def write(record: dict[str, Any]) -> None:
        if log:
            log.write(json.dumps(record) + "\n")
            log.flush()

    book = _Book(seats, write)
    started = time.monotonic()
    write({"type": "config", "mode": mode, "prompt_version": ARENA_PROMPT_VERSION, "arena_game": game, "arena": options,
           "seats": [{"slot": s.slot, "provider": getattr(s.player, "provider", None), "model": s.player.model} for s in seats],
           "provider": getattr(models[0], "provider", None), "model": models[0].model,
           "stage": str(stage), "seed": seed, "players": ["agent"] * n, "decision_ticks": decision_ticks, "speed": speed,
           "while_thinking": "hold", "max_seconds": max_seconds, "assist": True, **(config or {}), "system": rules})
    with BattleCityEnv() as env:
        obs, _ = env.reset(stage=str(stage), seed=seed, players=["agent"] * n, ticks_per_step=1 if realtime else decision_ticks,
                           max_ticks=int(max_seconds * 60), text=False, arena=options)
        result, obs, late, late_cost, late_unknown = (_realtime_loop if realtime else _turn_loop)(
            env, obs, seats, write, book, game, decision_ticks, speed, max_seconds, log_prompts, max_cost_usd, stop)
    summary = game_summary(seats, obs, book, mode=mode, arena_game=game, stage=str(stage), seed=seed, lone_side=lone_side, lone_slot=lone_slot,
                           result=result, won=None, game_seconds=round(obs["tick"] / 60, 1), end_tick=obs["tick"],
                           wall_seconds=round(time.monotonic() - started, 1), api_error=book.last_error, late_answers=late,
                           late_cost_usd=round(late_cost, 6), late_unfinished=late_unknown,
                           **({"winning_team": side_winner(obs, result)} if game == "one-against-two" else {}))
    write(summary)
    if log:
        log.close()
    return summary


def _out(obs: dict[str, Any], slot: int) -> bool:
    """Out of the game: no tank, no spare lives, and not on the way back."""
    p = obs["players"][slot]
    return my_tank(obs, slot) is None and p["lives"] <= 0 and p.get("state") not in ("spawning",)


def _back_too_late(obs: dict[str, Any], slot: int, decision_ticks: int) -> bool:
    """Turn mode: destroyed, and back only after this turn has played, so an answer now would do nothing and cost money."""
    p = obs["players"][slot]
    if my_tank(obs, slot) is not None or p.get("state") != "respawning" or p["lives"] <= 0:
        return False
    due = (p.get("spawn") or {}).get("reappearIn")
    return due is not None and due > decision_ticks * FRAME_MS


def _turn_loop(env, obs, seats, write, book, game, decision_ticks, speed, max_seconds, log_prompts, max_cost_usd, stop):
    result = None
    turn = 0
    while result is None:
        if stop is not None and stop.is_set():
            result = "stopped"
            break
        turn += 1
        prompts, threads, holders = {}, {}, {}
        for seat in seats:
            if _out(obs, seat.slot) or seat.slot in book.retired:
                continue
            if _back_too_late(obs, seat.slot, decision_ticks):
                seat.memory.turns.append(f"turn {turn}: your tank was destroyed, so you were not asked")
                del seat.memory.turns[: -seat.memory.size]
                continue
            prompts[seat.slot] = render_arena_turn(obs["views"][seat.slot], seat.slot, turn, seat.memory, decision_ticks, max_seconds, game)
            holders[seat.slot] = {}
            threads[seat.slot] = threading.Thread(target=ask, args=(seat.player, seat.rules, prompts[seat.slot], holders[seat.slot]), daemon=True)
            threads[seat.slot].start()
        for thread in threads.values():
            thread.join()
        actions: list[dict[str, Any]] = [{"move": "stop", "fire": False}] * len(seats)
        decisions = {}
        for seat in seats:
            holder = holders.get(seat.slot)
            if holder is None:
                continue
            if "error" in holder:
                book.api_error(seat, turn, obs["tick"], holder["error"])
                continue
            decision = holder["decision"]
            seat.count(decision)
            book.answered(seat)
            decisions[seat.slot] = decision
            if not decision.error:
                actions[seat.slot] = to_env_action(decision.move, bool(decision.fire), decision.cells, decision.then_face)
        before = obs
        obs, _, terminated, truncated, info = env.step(actions)
        for seat in seats:
            seat.deaths += info["events"][seat.slot]["deaths"]
            decision = decisions.get(seat.slot)
            if decision is None:
                continue
            outcome = arena_outcome(before, obs, decision.move or "stop", bool(decision.fire), info, seat.slot, decision.cells, decision.then_face)
            if decision.error:
                seat.memory.turns.append(f"turn {turn}: YOUR REPLY WAS UNUSABLE ({decision.error}); you stood still")
                del seat.memory.turns[: -seat.memory.size]
            else:
                seat.memory.record(turn, decision.move, bool(decision.fire), decision.plan or seat.memory.plan, outcome, decision.cells, decision.then_face)
            write({"type": "turn", "player": seat.slot, "turn": turn, "tick": before["tick"], **({"prompt": prompts[seat.slot]} if log_prompts else {}),
                   "decision": asdict(decision), "action": actions[seat.slot], "outcome": outcome, **cost_field(seat)})
        write({"type": "step", "turn": turn, "tick": before["tick"], "actions": actions, "after": state_of(obs)})
        if terminated or truncated:
            result = info["result"]
        elif max_cost_usd is not None and known_cost(seats) >= max_cost_usd:
            result = "cost_limit"
        else:
            result = book.verdict(obs)
    return result, obs, 0, 0.0, 0


def _doing(order: dict[str, Any], o: dict[str, Any], slot: int) -> str:
    """What the tank is doing now under its last order, for the real-time note. A distance counts from where a tank reappears (env.ts)."""
    text = f"{order_text(order['move'], order['fire'], order['cells'], order.get('then_face'))} (your order from turn {order['turn']}"
    a, b = my_tank(order["start"], slot), my_tank(o, slot)
    if b is None:
        return text + "; your tank is destroyed now)"
    if a is None or a["id"] != b["id"]:
        return text + "; your tank reappeared since, and any distance counts from where it reappeared)"
    to_go = _cells_to_go(order, o, slot)
    if to_go is not None and to_go <= 0:
        firing = ", firing whenever its gun is ready" if order["fire"] else ""
        return text + f"; it has driven that far and now stands still, facing {order['move']}{firing})"
    if to_go is not None:
        return text + f"; it drives {to_go:.1f} more cells, then stands still, facing {order['move']})"
    return text + "; it keeps doing this until your answer takes effect)"


def _realtime_loop(env, obs, seats, write, book, game, decision_ticks, speed, max_seconds, log_prompts, max_cost_usd, stop):
    result = None
    live = [_Live(len(seats)) for _ in seats]
    clock_start, tick_start, last_clock = time.monotonic(), obs["tick"], obs["tick"]
    fps = 60 * speed
    holder_obs = {"obs": obs}

    def advance(actions, ticks):
        new, _, terminated, truncated, info = env.step(actions, ticks=ticks)
        holder_obs["obs"] = new
        for seat, state in zip(seats, live):
            for total, step in zip(state.period, info["events"]):
                total["score"] += step["score"]
                total["deaths"] += step["deaths"]
                total["shots"] += step["shots"]
                for level, n in step["kills"].items():
                    total["kills"][level] += n
            seat.deaths += info["events"][seat.slot]["deaths"]
        return info["result"] if terminated or truncated else None

    def start_question(seat, state):
        o = holder_obs["obs"]
        state.asked += 1
        doing = "nothing yet (standing still)" if state.order is None else _doing(state.order, o, seat.slot)
        note, frames = realtime_note_arena(list(state.recent), speed, doing)
        prompt = render_arena_turn(o["views"][seat.slot], seat.slot, state.asked, seat.memory, frames, max_seconds, game, realtime_note=note, lookahead=True)
        holder: dict[str, Any] = {}
        thread = threading.Thread(target=ask, args=(seat.player, seat.rules, prompt, holder), daemon=True)
        thread.start()
        state.pending = {"turn": state.asked, "thread": thread, "holder": holder, "prompt": prompt, "asked_tick": o["tick"]}

    def take_answer(seat, state):
        o = holder_obs["obs"]
        pending = state.pending
        pending["taken"] = True
        decision = pending["holder"]["decision"]
        state.recent.append(o["tick"] - pending["asked_tick"])
        seat.count(decision)
        book.answered(seat)
        action = None if decision.error else to_env_action(decision.move, bool(decision.fire), decision.cells, decision.then_face)
        order = state.order
        outcome = None
        if order is not None:
            outcome = arena_outcome(order["start"], o, order["move"], order["fire"], {"events": state.period}, seat.slot, order["cells"], order.get("then_face"))
        if decision.error:
            seat.memory.turns.append(f"turn {pending['turn']}: YOUR REPLY WAS UNUSABLE ({decision.error}); your keys did not change")
            del seat.memory.turns[: -seat.memory.size]
        elif order is not None:
            seat.memory.record(order["turn"], order["move"], order["fire"], decision.plan or seat.memory.plan, outcome, order["cells"], order.get("then_face"))
        else:
            seat.memory.plan = decision.plan or seat.memory.plan
        write({"type": "turn", "player": seat.slot, "turn": pending["turn"], "asked_tick": pending["asked_tick"], "tick": o["tick"],
               **({"prompt": pending["prompt"]} if log_prompts else {}), "decision": asdict(decision), "action": action,
               "outcome_of_previous_order": outcome, "at": state_of(o), **cost_field(seat)})
        if action is not None:
            state.order = {"turn": pending["turn"], "move": decision.move, "fire": bool(decision.fire),
                           "cells": decision.cells if decision.move in DIRECTIONS else None, "then_face": decision.then_face, "start": o}
            state.period = _no_events(len(seats))
        return action

    for seat, state in zip(seats, live):
        start_question(seat, state)
    while result is None:
        if stop is not None and stop.is_set():
            result = "stopped"
            break
        o = holder_obs["obs"]
        due = tick_start + int((time.monotonic() - clock_start) * fps)
        if o["tick"] <= due:
            changes: dict[int, tuple[dict[str, Any], int, str]] = {}
            answered = []
            for k, (seat, state) in enumerate(zip(seats, live)):
                if state.pending is None or state.pending["thread"].is_alive():
                    continue
                answered.append(k)
                turn = state.pending["turn"]
                if "error" in state.pending["holder"]:
                    state.pending["taken"] = True
                    book.api_error(seat, turn, o["tick"], state.pending["holder"]["error"])
                else:
                    action = take_answer(seat, state)
                    if action is not None:
                        changes[k] = (action, turn, "model")
                if seat.slot in book.retired:
                    changes[k] = (RELEASE, turn, "release")  # no more orders: the tank stands still
            if changes:
                for k, (action, turn, source) in sorted(changes.items()):
                    write({"type": "input", "tick": o["tick"], "player": seats[k].slot, "action": action, "source": source, "turn": turn})
                result = advance([changes[k][0] if k in changes else None for k in range(len(seats))], 1)
                if result is not None:
                    break
            result = book.verdict(holder_obs["obs"])
            if result is not None:
                break
            if max_cost_usd is not None and known_cost(seats) >= max_cost_usd:
                result = "cost_limit"
                break
            for k in answered:
                if _out(holder_obs["obs"], seats[k].slot) or seats[k].slot in book.retired:
                    live[k].pending = None  # no more questions, so no more cost
                else:
                    start_question(seats[k], live[k])
            if changes or answered:
                continue
        o = holder_obs["obs"]
        if due > o["tick"]:
            result = advance([None] * len(seats), due - o["tick"])
            if result is not None:
                break
        o = holder_obs["obs"]
        if o["tick"] - last_clock >= CLOCK_EVERY_TICKS:
            write({"type": "clock", "tick": o["tick"]})
            last_clock = o["tick"]
        next_due = clock_start + (o["tick"] - tick_start + 1) / fps
        time.sleep(min(0.02, max(0.001, next_due - time.monotonic())))
    late, late_cost, late_unknown = 0, 0.0, 0
    for seat, state in zip(seats, live):
        pending = state.pending
        if pending is None or pending.get("taken"):
            continue
        pending["thread"].join(timeout=0 if result == "stopped" else LATE_WAIT_S)
        decision = pending["holder"].get("decision")
        if decision is None:
            late_unknown += "error" not in pending["holder"]
            continue
        late += 1
        late_cost += answer_cost(decision.model, decision.usage, seat.player.model) or 0.0
    return result, holder_obs["obs"], late, late_cost, late_unknown


def load_players(specs: list[dict[str, Any]], dry_run: bool = False, seed: int = 0) -> list[Any]:
    """One player per seat, from the same tables a duel uses (sweep._seat), or free stand-ins for a dry run. A stand-in spec
    can give dry_delay_s, how long it takes to answer."""
    if dry_run:
        return [_StandIn(spec, f"{seed}-{i}") for i, spec in enumerate(specs)]
    players = []
    for spec in specs:
        built = _player(tomllib.loads("\n".join(_seat("seat", spec)))["seat"])
        problem = missing_key_message(built)
        if problem:
            raise SystemExit(f"{spec.get('name')}: {problem}")
        players.append(make_player(built))
    return players


class _StandIn:
    """Answers without calling any API, with a fixed delay and random orders; it carries the name of the model it stands in for.
    A spec's dry_usage gives each answer those tokens at that model's price, to test the spending guard for free."""

    provider = "none"

    def __init__(self, spec: dict[str, Any], seed: str) -> None:
        self.model = f"stand-in-for-{spec.get('name') or spec.get('model')}"
        self.delay_s = float(spec.get("dry_delay_s") or 0.0)
        self.usage = dict(spec.get("dry_usage") or {})
        self.priced_as = spec.get("model") if self.usage else None
        self.rng = random.Random(f"arena-stand-in-{seed}")

    def decide(self, system: str, user: str) -> Decision:
        if self.delay_s:
            time.sleep(self.delay_s)
        move = self.rng.choice(MOVES)
        cells = then_face = None
        if move in DIRECTIONS and self.rng.random() < 0.6:
            cells = round(self.rng.uniform(0.5, 8.0), 1)
            then_face = self.rng.choice(DIRECTIONS) if self.rng.random() < 0.5 else None
        return Decision(move, self.rng.random() < 0.7, "Stand-in.", latency_s=self.delay_s, model=self.priced_as, usage=self.usage, cells=cells, then_face=then_face)


def main(argv: list[str] | None = None) -> int:
    """One game from a JSON file, as arena_sweep starts it: game, stage, seed, mode, decision_ticks, lone_side, lone_slot, seat_rotation, max_seconds, lives, seats, max_cost_usd, commit."""
    parser = argparse.ArgumentParser(description="Play one free-for-all or one-against-two game.")
    parser.add_argument("--config", required=True, help="the game, as JSON")
    parser.add_argument("--log", required=True, help="where to write the run log")
    parser.add_argument("--dry-run", action="store_true", help="free stand-in players; no API is called")
    args = parser.parse_args(argv)
    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    env_file = REPO / ".env"
    if not args.dry_run and env_file.exists():
        load_env_file(env_file)
    models = load_players(cfg["seats"], args.dry_run, cfg["seed"])
    settings = [{k: spec.get(k) for k in ("name", "provider", "model", "effort", "base_url", "max_output_tokens", "cache_rules")} for spec in cfg["seats"]]
    summary = run_arena_episode(models, game=cfg["game"], stage=str(cfg["stage"]), seed=cfg["seed"], mode=cfg["mode"], lone_side=cfg.get("lone_side", 0), lone_slot=cfg.get("lone_slot", 0),
                                decision_ticks=cfg["decision_ticks"], max_seconds=cfg["max_seconds"], lives=cfg.get("lives", LIVES), log_path=Path(args.log),
                                max_cost_usd=cfg.get("max_cost_usd"),
                                config={"names": [spec.get("name") for spec in cfg["seats"]], "seat_settings": settings, "seat_rotation": cfg.get("seat_rotation", 0),
                                        "commit": cfg.get("commit"), "dry_run": args.dry_run})
    print(json.dumps({k: summary[k] for k in ("result", "game_seconds", "total_cost_usd")}))
    return 0 if summary["result"] not in ("error", "invalid") else 1


if __name__ == "__main__":
    sys.exit(main())
