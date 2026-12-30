"""Break every partial-view check on purpose once (the plan's section 4) and see its test fail; restore each file
exactly. Run from anywhere: python3 -I -B breaks.py BATCH (engine | python | tools)."""
import hashlib
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path("${BCB_REPO}")
ENV = ROOT / "env"
PY = ROOT / "python"
NICE = ["nice", "-n", "10"]


def vitest(file, pattern):
    return (ENV, NICE + ["npx", "vitest", "run", file, "-t", pattern])


def unit(file, pattern):
    return (PY, NICE + [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-p", file, "-k", pattern])


ENGINE = [
    ("3 switch-off output", "env/src/env.ts", "    if (this.viewWindow != null) observation.viewWindow = this.viewWindow\n",
     "    observation.viewWindow = this.viewWindow ?? 0\n", vitest("test/partialview.test.ts", "byte for byte"), False),
    ("4 recorder installed with the switch off", "env/src/env.ts", "let killsReady = this.viewWindow == null",
     "let killsReady = false", vitest("test/partialview.test.ts", "engine's own killBot"), False),
    ("4 recorder changes the game", "env/src/partialview.ts", "    engineKillBot.call(this, bot, shooterId)\n",
     "    if (by !== 1) engineKillBot.call(this, bot, shooterId)\n", vitest("test/partialview.test.ts", "same game"), False),
    ("5 a touch counts as in view", "env/src/partialview.ts", "return box.x < window.x1 &&", "return box.x <= window.x1 &&",
     vitest("test/partialview.test.ts", "is the box of the design"), False),
    ("5/6 own bullets only of the tank on the field", "env/src/partialview.ts",
     "const isOwn = (b: { tankId: number }) => owners.get(b.tankId) === slot || (meObs != null && b.tankId === meObs.id)",
     "const isOwn = (b: { tankId: number }) => meObs != null && b.tankId === meObs.id",
     vitest("test/partialview.test.ts", "bullets by their middle"), False),
    ("6 other tanks keep their gun state", "env/src/partialview.ts", "  for (const key of GUN_FIELDS) delete copy[key]\n", "",
     vitest("test/partialview.test.ts", "nothing hidden leaks"), False),
    ("6 a hidden shooter is named", "env/src/partialview.ts",
     "const bullets = bulletsIn.map((b) => (named(b) ? b : ({ ...b, tankId: null } as unknown as BulletObservation)))",
     "const bullets = bulletsIn.map((b) => (named(b) || true ? b : ({ ...b, tankId: null } as unknown as BulletObservation)))",
     vitest("test/partialview.test.ts", "nothing hidden leaks"), False),
    ("7 a hint from every tank", "env/src/partialview.ts", "own.sight = playerSight(map, viewTanks, me)",
     "own.sight = playerSight(map, scene.tanks, me)", vitest("test/partialview.test.ts", "every hint in a view"), False),
    ("8 membership on the box cut to the map", "env/src/partialview.ts", "  const window = windowBox(meObs ?? start, cells)\n",
     "  const window = cutBox(windowBox(meObs ?? start, cells))\n",
     vitest("test/partialview.test.ts", "full window"), False),
    ("9 the window of a destroyed tank around the other start", "env/src/partialview.ts",
     "  const window = windowBox(meObs ?? start, cells)\n", "  const window = windowBox(meObs ?? SPAWNS[1 - slot], cells)\n",
     vitest("test/partialview.test.ts", "while its tank is destroyed"), False),
    ("10 enemies noted only once on the field", "env/src/env.ts", "    for (const flicker of scene.flickers) add(flicker.tank)\n",
     "", vitest("test/partialview.test.ts", "entered lists"), False),
    ("11 grenade kills credited to nobody", "env/src/partialview.ts",
     "records.push({ id: grenade[next++], by: slot, how: 'grenade' })", "records.push({ id: grenade[next++], by: null, how: 'grenade' })",
     vitest("test/partialview.test.ts", "grenade"), False),
    ("12 an autopilot seat allowed", "env/src/env.ts",
     "    if (viewWindow != null && pilots.some((p) => p !== 'agent')) throw new Error('the partial view is for agent players only')\n",
     "", vitest("test/partialview.test.ts", "is refused with versus"), False),
    ("viewer: the window not passed on", "env/viewer/replay.ts",
     "      ...(config.view_window != null ? { viewWindow: config.view_window } : {}),\n    }).observation\n    this.arena",
     "    }).observation\n    this.arena", vitest("test/viewer-replay.test.ts", "passes the partial view"), False),
    ("viewer: no label", "env/viewer/replay.ts", "  if (config.view_window != null) {", "  if (config.view_window === -1) {",
     vitest("test/viewer-replay.test.ts", "names the rule"), False),
]

PYTHON = [
    ("13 membership: own bullets of the tank on the field only (engine)", "env/src/partialview.ts",
     "const isOwn = (b: { tankId: number }) => owners.get(b.tankId) === slot || (meObs != null && b.tankId === meObs.id)",
     "const isOwn = (b: { tankId: number }) => meObs != null && b.tankId === meObs.id",
     unit("test_partial_view.py", "test_13_the_views_hold"), True),
    ("13 a hidden enemy in the view (engine)", "env/src/partialview.ts",
     "const tanksIn = obs.tanks.filter((t) => t.side === 'player' || inWindow(tankBox(t), window))",
     "const tanksIn = obs.tanks.filter((t) => t.side === 'player' || true)",
     unit("test_partial_view.py", "test_13_no_hidden_enemy"), True),
    ("13 a hidden shooter named (engine)", "env/src/partialview.ts",
     "const bullets = bulletsIn.map((b) => (named(b) ? b : ({ ...b, tankId: null } as unknown as BulletObservation)))",
     "const bullets = bulletsIn.map((b) => (named(b) || true ? b : ({ ...b, tankId: null } as unknown as BulletObservation)))",
     unit("test_partial_view.py", "test_13_no_hidden_shooter"), True),
    ("13 a hidden letter in YOUR LAST TURNS", "python/battle_city_bench/llm/prompt.py",
     '    lines += ["", "YOUR LAST TURNS:"] + ([f"  {t}" for t in memory.turns] or ["  (first turn)"])\n',
     '    lines += ["", "YOUR LAST TURNS:"] + ([f"  {t}" for t in memory.turns] or ["  (first turn)"]) + [f"  enemy {labels.enemies[i]}" for i in (view or {}).get("entered", [])[:3]]\n',
     unit("test_partial_view.py", "test_13_no_hidden_enemy"), False),
    ("14 an unlisted change to the rules", "python/battle_city_bench/llm/prompt.py",
     '    return _apply_edits(base, pv_edits(cells, talk), "partial-view")\n',
     '    return _apply_edits(base, pv_edits(cells, talk), "partial-view").replace("the eagle", "the Eagle", 1)\n',
     unit("test_partial_view.py", "test_only_the_listed_edits_differ"), False),
    ("15 the text states another window", "python/battle_city_bench/llm/prompt.py",
     "(everything within {view['cells']} cells of ", "(everything within {view['cells'] + 1} cells of ",
     unit("test_partial_view.py", "test_15"), False),
    ("16 letters by first sight", "python/battle_city_bench/llm/prompt.py",
     '        _check_view(obs, view, slot)\n        labels.enter(view["entered"])\n', '        _check_view(obs, view, slot)\n',
     unit("test_partial_view.py", "test_16"), False),
    ("17 the bullets rule allowed", "python/battle_city_bench/llm/run.py",
     "        if (p2 is None or teammate or versus or v13 or turn_lookahead or nohints or not assist or ammo is not None\n",
     "        if (p2 is None or teammate or versus or v13 or turn_lookahead or nohints or not assist\n",
     unit("test_partial_view.py", "test_refused_unless"), False),
    ("17 the standing-still rule allowed", "python/battle_city_bench/llm/run.py",
     "                or still_limit is not None or powerups_hurt or joint or armor_pair is not None or eagle_open is not None):\n",
     "                or powerups_hurt or joint or armor_pair is not None or eagle_open is not None):\n",
     unit("test_partial_view.py", "test_refused_unless"), False),
    ("17 a window size outside the constants", "python/battle_city_bench/llm/prompt.py",
     "    if type(cells) is not int or (cells not in VIEW_CELLS_CANDIDATES and cells != FULL_VIEW_CELLS):\n",
     "    if type(cells) is not int or cells < 1:\n",
     unit("test_partial_view.py", "test_only_the_stated_window_sizes"), False),
    ("24 a model allowed", "python/battle_city_bench/llm/run.py",
     '        if not (getattr(player, "scripted", False) is True and getattr(p2, "scripted", False) is True):\n',
     '        if False:\n', unit("test_partial_view.py", "test_refused_unless"), False),
    ("25 the global observation rendered", "python/battle_city_bench/llm/prompt.py",
     '    if view is None and obs.get("viewWindow") is not None:\n', '    if False:\n',
     unit("test_partial_view.py", "test_25"), False),
]

TOOLS = [
    ("tools: the interval's upper index", "results/2026-12-07-partial-view/tools/pv_common.py",
     "    return xs[int(0.025 * n)], xs[int(0.975 * n) - 1], statistics.stdev(xs)",
     "    return xs[int(0.025 * n)], xs[int(0.975 * n)], statistics.stdev(xs)",
     unit("test_pv_tools.py", "test_the_interval_is_the_house"), False),
    ("tools: the tie rule", "results/2026-12-07-partial-view/tools/pv_window.py", "TIE_POINTS = 2.0", "TIE_POINTS = 2.5",
     unit("test_pv_tools.py", "test_the_largest_size"), False),
    ("tools: rule (a) strict", "results/2026-12-07-partial-view/tools/pv_window.py",
     "    return turns > 0 and sees_all <= RULE_A_MAX * turns + 1e-9", "    return turns > 0 and sees_all < RULE_A_MAX * turns",
     unit("test_pv_tools.py", "test_rules_a_and_b"), False),
    ("tools: a message after the first sight counts", "results/2026-12-07-partial-view/tools/pv_common.py",
     's["turn"] < first_seen)', 's["turn"] <= first_seen)',
     unit("test_pv_tools.py", "test_sightings_scramble"), False),
    ("tools: the reference turn is the arrival", "results/2026-12-07-partial-view/tools/pv_common.py",
     '"ref": written["turn"],', '"ref": r["turn"],', unit("test_pv_tools.py", "test_the_report_runs"), False),
    ("tools: the gate's 105 bound strict", "results/2026-12-07-partial-view/tools/pv_gate.py",
     'if base and p1 >= th["MDE_105"]:', 'if base and p1 > th["MDE_105"]:', unit("test_pv_tools.py", "test_the_one_comparison"), False),
    ("tools: the Haiku talk arm with the silent games too", "results/2026-12-07-partial-view/tools/pv_gate.py",
     'talk = read_wins(TALK6, lambda n: "-talk_" in n and "_seed6." in n)', 'talk = read_wins(TALK6, lambda n: "talk_" in n and "_seed6." in n)',
     unit("test_pv_tools.py", "test_the_haiku_pairs"), False),
]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build():
    subprocess.run(NICE + ["npm", "run", "build"], cwd=ENV, check=True, capture_output=True)


def main(batch):
    cases = {"engine": ENGINE, "python": PYTHON, "tools": TOOLS}[batch]
    dist = ENV / "dist" / "server.mjs"
    dist_before = sha(dist)
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    # Every test command must pass, and run at least one test, before anything is broken.
    for cwd, cmd in {(str(c[4][0]), tuple(c[4][1])): None for c in cases}:
        run = subprocess.run(list(cmd), cwd=cwd, capture_output=True, text=True, env=env)
        out = run.stdout + run.stderr
        ran = ("Ran 0 tests" not in out and "NO TESTS RAN" not in out and "no tests" not in out.lower()
               and ("passed" in out or "OK" in out))
        assert run.returncode == 0 and ran, (cmd, run.returncode, out[-800:])
    print("baseline: every test command passes unbroken", flush=True)
    results = []
    for name, rel, old, new, (cwd, cmd), rebuild in cases:
        path = ROOT / rel
        original = path.read_text()
        assert original.count(old) == 1, (name, original.count(old))
        before = sha(path)
        try:
            path.write_text(original.replace(old, new))
            if rebuild:
                build()
            run = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=env)
            caught = run.returncode != 0
        finally:
            path.write_text(original)
            assert sha(path) == before, name
            if rebuild:
                build()
        results.append((name, caught))
        print(f"{'CAUGHT' if caught else 'MISSED'}  {name}", flush=True)
    assert sha(dist) == dist_before, "the engine bundle changed"
    print(f"{sum(c for _, c in results)} of {len(results)} caught")
    return 0 if all(c for _, c in results) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
