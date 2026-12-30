"""Does firing while driving win the duel by itself? Free: two scripts with no model, the same in everything but one habit.

"stand" is the hint-following duel script (results/2026-11-04-duel-35-maps/tools/scripted_duels.py): when its line of fire reaches the opponent's eagle it stands (or turns) and fires,
as the hint words it. "drive" does the same, but on such an answer it drives on along that line while firing. Each plays the other from both sides under the mirrored rules, versus-4 prompt.
Two exact copies race in lock step, so a tiny edge decides every game. So there are four tests: exact copies; 30% of answers random from one stream for both sides (still in step); and 10% and 30%
random with each side its own stream, so the sides fall out of step as real players do. Every map and seed has its own streams, and each pair of streams is played with the habit on either side, so stream luck cancels.
Usage: habit_duels.py SCRIPTED_DUELS_DIR LABEL MAPS SEEDS PARALLEL (BCB_RUNS names the log folder)"""
import re, sys
sys.path.insert(0, sys.argv[1])
from scripted_duels import LINE, Decision, Noisy, maps_of, play

FACING = re.compile(r"^YOU: .*?facing (up|down|left|right)", re.M)


class Stand(Noisy):
    def __init__(self, seed, noise):
        super().__init__(seed, noise, "stand")


class Drive(Noisy):
    def __init__(self, seed, noise):
        super().__init__(seed, noise, "drive")

    def decide(self, system, user):
        d = super().decide(system, user)  # the same draws as Stand, whatever the view
        if d.plan != "Fire at the eagle.":
            return d
        m = LINE.search(user)
        return Decision(m.group(2) or FACING.search(user).group(1), True, "Drive on, firing at the eagle.", cells=1.0)


label, maps, seeds, parallel = sys.argv[2], maps_of(sys.argv[3]), maps_of(sys.argv[4]), int(sys.argv[5])
MAKE = {"stand": Stand, "drive": Drive}


def seat(kind, stream, noise):
    return lambda: MAKE[kind](stream, noise)


def games(pairs, noise, first, second):
    return [{"stage": m, "seed": s, "p1": seat(a, 10000 * m + s + first, noise), "p2": seat(b, 10000 * m + s + second, noise), "p1name": a, "p2name": b, "mirrored": True} for m in maps for s in seeds for a, b in pairs]


for noise, apart in ((0.0, False), (0.3, False), (0.1, True), (0.3, True)):
    base, second = f"{label}-n{int(noise * 100)}{'x' if apart else ''}", 1000 if apart else 0
    play(f"{base}-mixed", games((("stand", "drive"), ("drive", "stand")), noise, 0, second), parallel, cap=1e9)
    for kind in MAKE:
        play(f"{base}-control-{kind}", games(((kind, kind),), noise, 0, second), parallel, cap=1e9)
        if apart:  # the same two streams the other way round: under the mirrored rules, exactly the mirror image of the game above
            play(f"{base}-mirror-{kind}", games(((kind, kind),), noise, second, 0), parallel, cap=1e9)
