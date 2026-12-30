"""Pre-checks of the registered partial-view test (plan section 6; Amendment 2). Read-only: hashes, git read-only
commands, the scan of seeds. Writes prechecks.json and the test's code manifest (before the first test game)."""
import csv, datetime as dt, hashlib, json, subprocess, sys
from pathlib import Path
from zoneinfo import ZoneInfo
REPO = Path("${BCB_REPO}")
SP = Path(sys.argv[1])
OUT = REPO / "results/2026-12-08-partial-view-test/outputs"
PRACTICE = REPO / "results/2026-12-08-partial-view-practice"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def git(*a): return subprocess.run(["git", *a], cwd=REPO, capture_output=True, text=True).stdout
now = dt.datetime.now(ZoneInfo("America/New_York"))
manifest = [l.split(None, 1) for l in (PRACTICE / "outputs/code_manifest_before.txt").read_text().splitlines() if l and not l.startswith("#")]
files = []
for h, f in manifest:
    f = f.strip(); cur = sha(REPO / f)
    files.append({"file": f, "practice_sha256": h, "now_sha256": cur, "same": cur == h})
changed = [x["file"] for x in files if not x["same"]]
diff = git("diff", "b992566", "--", "python/battle_city_bench/llm/prompt.py")
plus = [l for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++")]
minus = [l for l in diff.splitlines() if l.startswith("-") and not l.startswith("---")]
head = git("rev-parse", "HEAD").strip()
sys.path.insert(0, str(REPO / "python"))
from battle_city_bench.llm import prompt
status_game = git("status", "--short", "--", "env", "python", "battle-city", "results/2026-12-07-partial-view",
                  "results/2026-11-14-team-fixes/tools", "results/2026-11-04-baselines/tools", "results/2026-11-04-statistics/tools")
bundle = REPO / "env/dist/server.mjs"
newer = [str(p.relative_to(REPO)) for d in ("env/src", "battle-city/src") for p in (REPO / d).rglob("*")
         if p.is_file() and p.stat().st_mtime > bundle.stat().st_mtime]
a2 = list(csv.DictReader(open(SP / "a2/game_list.tsv"), delimiter="\t"))
a2_seeds = sorted({int(r["seed"]) for r in a2 if r["seed"].lstrip("-").isdigit()})
scan = json.loads((SP / "pvtest/seed_scan.json").read_text())
donors = {}
for view in (8, 26):
    for s in (1, 2, 3):
        for m in range(1, 36):
            p = PRACTICE / "runs" / f"pv-share_r{view}_stage{m}_seed{s}.jsonl"
            donors[p.name] = sha(p) if p.is_file() else None
out = {
    "written": now.strftime("%Y-%m-%d %-I:%M:%S %p ET"),
    "head": head, "head_is_f10b374": head.startswith("f10b374"),
    "commits_after_f10b374": git("log", "--oneline", "f10b374..HEAD").splitlines(),
    "code_files_checked": len(files), "code_files_same_as_practice": sum(x["same"] for x in files),
    "code_files_changed": changed,
    "prompt_py_diff_against_b992566": {"added_lines": plus, "removed_lines": minus,
                                       "only_VIEW_CELLS_and_its_comment": len(plus) == 2 and len(minus) == 2
                                       and any("VIEW_CELLS: int | None = 8" in l for l in plus)
                                       and any("VIEW_CELLS: int | None = None" in l for l in minus)
                                       and all(l.lstrip("+-").startswith("#") or "VIEW_CELLS: int | None" in l for l in plus + minus)},
    "prompt_py_practice_sha256_equals_b992566": sha_b == files[[x["file"] for x in files].index("python/battle_city_bench/llm/prompt.py")]["practice_sha256"] if (sha_b := hashlib.sha256(subprocess.run(["git", "show", "b992566:python/battle_city_bench/llm/prompt.py"], cwd=REPO, capture_output=True).stdout).hexdigest()) else None,
    "VIEW_CELLS": prompt.VIEW_CELLS, "VIEW_CELLS_is_8": prompt.VIEW_CELLS == 8,
    "VIEW_CELLS_CANDIDATES": list(prompt.VIEW_CELLS_CANDIDATES), "FULL_VIEW_CELLS": prompt.FULL_VIEW_CELLS,
    "engine_bundle_sha256": sha(bundle), "engine_bundle_equals_practice": sha(bundle).startswith("e5e82c08"),
    "engine_sources_newer_than_bundle": newer,
    "git_status_of_game_code": status_game.splitlines(),
    "variations_14_16": {
        "disk_scan": scan["stats"], "disk_scan_hits": scan["hits"],
        "disk_scan_scope": "every .jsonl under the repo (runs/ and the practice folder included) and the scratchpad: config line seed, file name, and rows' seed/variation fields; member names of every archive in the scratchpad and of repo archives made since 7 Dec 6 pm ET (older repo archives are in the A2 list)",
        "a2_list": str(SP / "a2/game_list.tsv"), "a2_rows": len(a2), "a2_has_variation_column": "seed" in a2[0],
        "a2_seeds_present": a2_seeds, "a2_rows_with_14_15_16": sum(r["seed"] in ("14", "15", "16") for r in a2),
        "test_runs_folder_empty_before": not any((REPO / "results/2026-12-08-partial-view-test/runs").iterdir()),
    },
    "donors": {"count": len(donors), "missing": [k for k, v in donors.items() if v is None]},
}
out["all_pass"] = bool(out["head_is_f10b374"] and changed == ["python/battle_city_bench/llm/prompt.py"]
                       and out["prompt_py_diff_against_b992566"]["only_VIEW_CELLS_and_its_comment"]
                       and out["prompt_py_practice_sha256_equals_b992566"] and out["VIEW_CELLS_is_8"]
                       and out["engine_bundle_equals_practice"] and not newer and not status_game.strip()
                       and not scan["hits"] and out["variations_14_16"]["a2_rows_with_14_15_16"] == 0
                       and out["variations_14_16"]["test_runs_folder_empty_before"] and not out["donors"]["missing"])
(OUT / "prechecks.json").write_text(json.dumps(out, indent=1) + "\n")
(OUT / "donor_sha256.json").write_text(json.dumps(donors, indent=1) + "\n")
lines = [f"# SHA-256 of the code that plays and scores the test games, taken before the first test game ({out['written']})"]
lines += [f"{x['now_sha256']}  {x['file']}" for x in files]
(OUT / "code_manifest_before.txt").write_text("\n".join(lines) + "\n")
print(json.dumps({k: v for k, v in out.items() if k not in ("variations_14_16",)}, indent=1)[:3000])
print("variations_14_16:", json.dumps({k: v for k, v in out["variations_14_16"].items() if k != "disk_scan_scope"}))
