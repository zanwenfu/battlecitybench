"""The whole-state hash around the checkpoint check, for one code (plan sections 2 and 5.2). Adapted from
results/2026-11-08-replay-newer/tools/full_state.py: the same hash (every observation the engine reports, after the
reset and after every step, as sorted compact JSON, into one SHA-256 per game), here with a per-code path, a time limit
per game, and a count of the checkpoints the check compared.

The code is chosen by the environment, before this module is imported:
    A2_CODE_PY           the code's python/ folder (its battle_city_bench package is the one imported)
    BATTLE_CITY_SERVER   the code's built game server (read by that package's env.py)
Free: no model, no key.
"""
import hashlib, json, os, signal, sys, time

CODE_PY = os.path.realpath(os.environ["A2_CODE_PY"])
sys.path.insert(0, CODE_PY)
import battle_city_bench  # noqa: E402
from battle_city_bench.env import BattleCityEnv  # noqa: E402
from battle_city_bench.llm import replay  # noqa: E402

if not os.path.realpath(battle_city_bench.__file__).startswith(CODE_PY + os.sep):
    raise SystemExit(f"battle_city_bench came from {battle_city_bench.__file__}, not {CODE_PY}")
LIMIT_S = 600  # plan section 5.2: passing it is an error


class Hashing(BattleCityEnv):
    last = None
    each = False      # also keep one hash per step (the break check uses it to find the first difference)
    compared = 0      # checkpoints the check compared, counted through replay.same_state

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.sha, self.steps, self.final, self.step_hashes = hashlib.sha256(), 0, None, []
        Hashing.last = self

    def _note(self, obs):
        b = json.dumps(obs, sort_keys=True, separators=(",", ":")).encode()
        self.sha.update(b)
        self.steps += 1
        self.final = obs
        if Hashing.each:
            self.step_hashes.append(hashlib.sha256(b).hexdigest())

    def reset(self, *a, **k):
        out = super().reset(*a, **k)
        self._note(out[0])
        return out

    def step(self, *a, **k):
        out = super().step(*a, **k)
        self._note(out[0])
        return out


replay.BattleCityEnv = Hashing
_same_state = replay.same_state


def _counting_same_state(*a, **k):
    Hashing.compared += 1
    return _same_state(*a, **k)


replay.same_state = _counting_same_state


def _alarm(signum, frame):
    raise TimeoutError(f"passed the {LIMIT_S} s limit")


def replay_one(path):
    """Replay one log through the checkpoint check with the whole-state hash. Returns the result fields of a row."""
    row = {}
    t0 = time.time()
    Hashing.last, Hashing.compared = None, 0
    old = signal.signal(signal.SIGALRM, _alarm)
    signal.alarm(LIMIT_S)
    try:
        problems = replay.verify_log(path)
        h = Hashing.last
        real = [p for p in problems if p != replay.NO_CHECKPOINTS]
        row.update(digest=h.sha.hexdigest(), steps=h.steps, frames=(h.final or {}).get("tick"),
                   status=(h.final or {}).get("status"), checkpoints_compared=Hashing.compared,
                   problems_n=len(real), problems=[p[:300] for p in real[:3]],
                   no_checkpoints=replay.NO_CHECKPOINTS in problems)
        if Hashing.each:
            row["step_hashes"] = h.step_hashes
    except BaseException as e:  # noqa: BLE001 -- every failure is a row, never a crash of the pass
        if isinstance(e, KeyboardInterrupt):
            raise
        row["error"] = f"{type(e).__name__}: {str(e)[:300]}"
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, old)
    row["seconds"] = round(time.time() - t0, 3)
    return row
