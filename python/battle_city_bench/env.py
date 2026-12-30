"""Python client for the Battle City agent environment.

Starts the Node environment server (env/dist/server.mjs) as a child process and talks to it
over stdin/stdout, one JSON message per line. Everything runs locally; no network is used.
"""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

# python/battle_city_bench/env.py -> repository root
DEFAULT_SERVER = Path(__file__).resolve().parents[2] / "env" / "dist" / "server.mjs"

Action = Mapping[str, Any]


class EnvError(RuntimeError):
    """The environment server rejected a request or stopped unexpectedly."""


class BattleCityEnv:
    """One Battle City episode at a time, with a Gymnasium-style reset/step API.

    The game only advances inside step(), so agents can take as long as they need to decide.
    """

    def __init__(self, server_path: str | os.PathLike[str] | None = None, node: str = "node") -> None:
        path = Path(server_path or os.environ.get("BATTLE_CITY_SERVER") or DEFAULT_SERVER)
        if not path.exists():
            raise FileNotFoundError(
                f"environment server not found at {path}; build it with: cd env && npm install && npm run build"
            )
        self._proc = subprocess.Popen(
            [node, str(path)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            bufsize=1,
            # Its own session, so a Ctrl+C meant for us doesn't kill the game before we finish the
            # log; it still exits as soon as we close its stdin or exit.
            start_new_session=True,
        )
        self._next_id = 0

    def info(self) -> dict[str, Any]:
        """Server version, built-in stage names and the length of one tick in ms."""
        return self._call("info")

    def reset(
        self,
        *,
        stage: str | int | Mapping[str, Any] = "1",
        seed: int = 0,
        players: Sequence[str] = ("agent",),
        ticks_per_step: int = 4,
        max_ticks: int = 36_000,
        text: bool = True,
        versus: bool = False,
        versus_game: str = "duel",
        collect_hit: str = "respawn",
        base_routes: bool = False,
        hit_times: bool = False,
        mirrored: bool = False,
        fair_pickups: bool = False,
        arena: Mapping[str, Any] | None = None,
        ammo: int | None = None,
        fire_once: bool = False,
        still_limit: int | None = None,
        powerups_hurt: bool = False,
        armor_pair: int | None = None,
        eagle_open: Sequence[str] | None = None,
        view_window: int | None = None,
    ) -> tuple[dict[str, Any], dict[str, Any]]:
        """Start a new episode and return (observation, info).

        players has one entry per player slot (P1, P2): "agent" or "autopilot". versus (two agents): a duel with no
        enemy tanks, on the stage's map made the same from both sides; the observation's "views" hold what each
        player sees (env versus-view.ts). versus_game "collect" is the power-up race instead of the duel (env versus.ts),
        and collect_hit what a hit does in it ("respawn" or "freeze"). base_routes adds each tank's route to the
        other's eagle to the duel's views (prompt versus-3); hit_times, when a shot from each spot, line and route to an
        eagle would hit it, the engine playing the shots out (prompt versus-4). mirrored makes the two sides exact mirror
        images where the engine is not (bullets, terrain and eagle hits, turn snaps and ice; env versus.ts); runs log it.
        fair_pickups (with mirrored): a power-up both tanks touch in the same frame goes to the tank on whose side of the
        map it lies, where the engine gives it to P1 (env versus.ts); runs log it.
        arena: 2 to 7 agents and no enemy tanks, for the free-for-all and one against two (env arena.ts): its options are
        teams, lives, starts, respawn, eagles, rotation and views; the observation's "views" hold what each player sees.
        ammo: the limited-bullets rule (classic game only): each agent player gets this many bullets for the whole game
        and can't fire once they're spent; each player's "bulletsLeft" is in the observation. fire_once (with ammo): each
        action fires at most one bullet (prompt 1.2-ammo2); without it a fire action keeps firing whenever the gun can.
        still_limit: standing still costs a life (classic game, agents only; env rules.ts): a player tank that hasn't
        moved for this many frames in a row is destroyed, even with a shield; each player's "stillFrames" is in the
        observation. powerups_hurt: a power-up that touches a player tank destroys it and gives nothing (classic game,
        agents only); the power-up routes are left out. Step events then count "stillDeaths" / "pickupDeaths".
        armor_pair: armor needs both tanks (classic game, two agents; env armorpair.ts): an enemy armor tank is destroyed
        only when both player tanks hit it within this many frames of each other; a lone hit does no damage.
        eagle_open: the eagle's wall open on these sides ("top", "left", "right"; classic game; env eagleopen.ts): no brick
        or steel there for the whole game, and the shovel leaves them open.
        view_window: the partial view (classic game, agents only; env partialview.ts): each player tank sees enemy tanks,
        bullets and power-ups only within this many cells of its tank on each side. The observation then carries
        "viewWindow" and no per-tank hints; its "views" hold one view per player, each with a "view" field and its hints
        worked out from what that tank sees; each step's info lists the enemies destroyed ("killed").
        """
        result = self._call(
            "reset",
            stage=stage if isinstance(stage, Mapping) else str(stage),
            seed=seed,
            players=list(players),
            ticksPerStep=ticks_per_step,
            maxTicks=max_ticks,
            text=text,
            **({"versus": True} if versus else {}),
            **({"versusGame": versus_game} if versus and versus_game != "duel" else {}),
            **({"collectHit": collect_hit} if versus and versus_game == "collect" and collect_hit != "respawn" else {}),
            **({"baseRoutes": True} if versus and base_routes else {}),
            **({"hitTimes": True} if versus and hit_times else {}),
            **({"mirrored": True} if versus and mirrored else {}),
            **({"fairPickups": True} if versus and mirrored and fair_pickups else {}),
            **({"arena": dict(arena)} if arena is not None else {}),
            **({"ammo": ammo} if ammo is not None else {}),
            **({"fireOnce": True} if fire_once else {}),
            **({"stillLimit": still_limit} if still_limit is not None else {}),
            **({"powerUpsHurt": True} if powerups_hurt else {}),
            **({"armorPair": armor_pair} if armor_pair is not None else {}),
            **({"eagleOpen": list(eagle_open)} if eagle_open is not None else {}),
            **({"viewWindow": view_window} if view_window is not None else {}),
        )
        return result["observation"], result["info"]

    def step(
        self, actions: Action | None | Iterable[Action | None] = (), ticks: int | None = None
    ) -> tuple[dict[str, Any], float, bool, bool, dict[str, Any]]:
        """Apply one action per agent player and return (observation, reward, terminated, truncated, info).

        An action is {"move": "up" | "down" | "left" | "right" | "stop", "fire": bool}.
        With a single agent you can pass the action itself instead of a list. None keeps that
        player's keys as they are. ticks overrides ticks_per_step for this step only.
        """
        if actions is None or isinstance(actions, Mapping):
            actions = [actions]
        else:
            actions = list(actions)
        args: dict[str, Any] = {"actions": actions}
        if ticks is not None:
            args["ticks"] = ticks
        result = self._call("step", **args)
        return (
            result["observation"],
            result["reward"],
            result["terminated"],
            result["truncated"],
            result["info"],
        )

    def close(self) -> None:
        if self._proc.poll() is None:
            try:
                self._call("close")
            except (EnvError, OSError):
                pass
            self._proc.wait(timeout=5)
        for pipe in (self._proc.stdin, self._proc.stdout):
            if pipe is not None and not pipe.closed:
                pipe.close()

    def __enter__(self) -> BattleCityEnv:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    def _call(self, cmd: str, **args: Any) -> Any:
        self._next_id += 1
        request = {"id": self._next_id, "cmd": cmd, "args": args}
        try:
            self._proc.stdin.write(json.dumps(request) + "\n")
            self._proc.stdin.flush()
        except BrokenPipeError as error:
            raise EnvError(f"environment server exited with code {self._proc.poll()}") from error
        line = self._proc.stdout.readline()
        if not line:
            raise EnvError(f"environment server exited with code {self._proc.wait()}")
        message = json.loads(line)
        if message.get("id") != self._next_id:
            raise EnvError(f"response id {message.get('id')} does not match request id {self._next_id}")
        if not message["ok"]:
            raise EnvError(message["error"])
        return message["result"]
