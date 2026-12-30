"""Tests of code_check.py (plan section 4; Amendment 3). Free and light: git reads, two esbuild runs of under a second
each with the repo's locked esbuild 0.25.12, and a few small archives read, all in a temporary folder.

1. Run 1's recorded code36 facts pass with the corrected value. A work folder laid out as on the machine holds code36
   with its COMMIT file as run 1 read it ('01fb61e'), its Python package from commit 01fb61e (run 1 recorded the same
   20 files with the same SHA-256), and the server built from the env/ and battle-city/ of 01fb61e (the trees of
   01fb61e, a05279c and dd00558 are the same), which is byte for byte the server run 1 found (259,713 bytes,
   4596c5aca704455d...). The current code b992566 goes beside it, as on the machine. The check must PASS and print
   "COMMIT 01fb61e" in its table.
2. A planted wrong commit still stops it: COMMIT 'a05279c' (the 8 Dec expected text), 'deadbee', '01fb61f', and no
   COMMIT file each give exit 1 and name the mismatch. A planted server change stops it too.
3. The tool's table must agree with code_map.tsv: the old code36 text ('a05279c') put back in the map stops the check.
4. Every expected COMMIT text and server hash prefix equals what the folder's own job printed on Duke (the job scripts
   print `code $(cat $CODE/COMMIT), server <first 16 hex digits of sha256>`), read from the logs committed in results/.
5. (Only when A2_DUKE_DIR names the folder with the Duke archive's manifest-all.tsv.gz, SHA-256 pinned) every expected
   server size equals the manifest's, each COMMIT file is 8 bytes (7 hex digits and a newline), and code36's COMMIT
   file was last written after 01fb61e and before a05279c existed.

    nice -n 10 python3 -I results/2026-12-08-replay-second-machine/tools/test_code_check.py -v
    (or with A2_DUKE_DIR=<folder with manifest-all.tsv.gz> before it, for test 5)
"""
import csv, gzip, hashlib, importlib.util, io, os, re, shutil, subprocess, sys, tarfile, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
A2 = HERE.parent
REPO = A2.parents[1]
RUN1 = A2 / "outputs" / "run1" / "out" / "job"
ESB = REPO / "env" / "node_modules" / ".bin" / "esbuild"
# For planted-defect rounds only: another copy of the tool (beside its a2common.py) or of the map can be tested.
TOOL = Path(os.environ.get("A2_TEST_CODE_CHECK") or HERE / "code_check.py")
CMAP = Path(os.environ.get("A2_TEST_CODE_MAP") or A2 / "code_map.tsv")
_spec = importlib.util.spec_from_file_location("code_check", TOOL)
code_check = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(code_check)  # its main() does not run on import

CURRENT = "b992566ac56dff8ac8d3f732d656eb6afb7b6544"
# What run 1 (Tue 8 Dec 2026, 3:10-3:16 pm ET) recorded for code36 (outputs/run1/out/job/code_check.md and
# code_hashes.tsv) and for the current code beside it.
RUN1_CODE36 = {"commit_text": "01fb61e", "server_bytes": 259713,
               "server_sha256": "4596c5aca704455d07efe12d0463be7c17986ff2fec3b543a666d896948f08f5", "package_files": 20}
RUN1_CURRENT = {"server_bytes": 272892, "server_sha16": "e5e82c08c3c496bf"}
# The job log of each Duke folder's games, committed in results/: (folder, archive or None, file, the logged step).
JOB_LOGS = [
    ("code35", None, "2026-11-08-q1q2/cluster/bcb-q12-13481861.log", "paid"),
    ("code36", "2026-11-08-new-rules-2/logs/still-results.tar.xz", "bcb-still-13483490.log", "paid"),
    ("code37", "2026-11-08-new-rules-2/logs/still2-results.tar.xz", "bcb-still2-13484067.log", "paid"),
    ("code38", "2026-11-08-final-runs/logs/final-results.tar.xz", "bcb-final-13485483.log", "paid"),
    ("code42", None, "2026-11-09-full-package/cluster/logs/bcb-full-13486081.log", "half1"),
    ("code42", None, "2026-11-09-full-package/cluster/logs/bcb-full-13486153.log", "half2"),
]
LOGGED = re.compile(r"^(?:(\w+): )?code ([0-9a-f]{7}), server ([0-9a-f]{16}), on ", re.M)
MANIFEST_SHA = "c1a0821343d69afd1d22e4d3e0f2278fab09d4a228a9259eeec27af1d8438849"  # duke_scan.py's pin


def git(*a):
    return subprocess.run(["git", "-C", str(REPO), *a], check=True, capture_output=True).stdout


def unpack(commit, paths, dest):
    dest.mkdir(parents=True, exist_ok=True)
    subprocess.run(["tar", "-x", "-C", str(dest)], input=git("archive", "--format=tar", commit, "--", *paths), check=True)


def build_server(commit, dest):
    """The engine bundle of a commit, built as build_inputs_a2.sh builds the laptop's expected bundles."""
    unpack(commit, ["env", "battle-city"], dest)
    subprocess.run([str(ESB), "src/server.ts", "--bundle", "--platform=node", "--format=esm", "--target=node18",
                    "--outfile=dist/server.mjs", "--log-level=warning"], cwd=dest / "env", check=True, capture_output=True)
    return dest / "env" / "dist" / "server.mjs"


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


class CodeCheckTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if shutil.which("git") is None or not ESB.exists():
            raise unittest.SkipTest("needs git and the repo's esbuild (cd env && npm ci)")
        ver = subprocess.run([str(ESB), "--version"], capture_output=True, text=True).stdout.strip()
        if ver != "0.25.12":
            raise unittest.SkipTest(f"esbuild {ver}, not the locked 0.25.12")
        cls._tmp = tempfile.TemporaryDirectory(prefix="a2-code-check-test-")
        T = cls.T = Path(cls._tmp.name)
        cls.server36 = build_server("01fb61e", T / "b36")
        cls.server_cur = build_server(CURRENT, T / "bcur")
        unpack("01fb61e", ["python/battle_city_bench"], T / "py36")
        unpack(CURRENT, ["python/battle_city_bench"], T / "pycur")
        # The list: the standing-still games of the committed list (Duke, code36), as the machine reads it.
        lines = (A2 / "game_list.tsv").read_text(encoding="utf-8").splitlines()
        hdr = lines[0].split("\t")
        fo, fa, wh = hdr.index("folder"), hdr.index("family"), hdr.index("where")
        rows = [l for l in lines[1:] if l.split("\t")[fo] == "2026-11-08-new-rules-2"
                and l.split("\t")[fa] == "T1 standing-still rule, models" and l.split("\t")[wh] != "laptop"]
        assert len(rows) == 84, len(rows)
        cls.list = T / "list.tsv"
        cls.list.write_text("\n".join([lines[0], *rows[:3]]) + "\n", encoding="utf-8")
        cls.exp = T / "expected_bundles.tsv"
        cls.exp.write_text(f"commit\tserver_sha256\n{CURRENT}\t{sha256(cls.server_cur)}\n")

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def work(self, commit_text="01fb61e"):
        """A work folder laid out as on the machine: duke/code36 and codes/<current>."""
        W = Path(tempfile.mkdtemp(dir=self.T))
        d = W / "duke" / "code36"
        shutil.copytree(self.T / "py36" / "python", d / "python")
        (d / "env" / "dist").mkdir(parents=True)
        shutil.copyfile(self.server36, d / "env" / "dist" / "server.mjs")
        if commit_text is not None:
            (d / "COMMIT").write_text(commit_text + "\n")
        c = W / "codes" / CURRENT[:12]
        shutil.copytree(self.T / "pycur" / "python", c / "python")
        (c / "env" / "dist").mkdir(parents=True)
        shutil.copyfile(self.server_cur, c / "env" / "dist" / "server.mjs")
        return W

    def check(self, W, cmap=None):
        out = W / "out"
        p = subprocess.run([sys.executable, "-I", str(TOOL), str(self.list),
                            str(cmap or CMAP), str(W), str(self.exp), str(out)],
                           capture_output=True, text=True)
        md = (out / "code_check.md").read_text() if (out / "code_check.md").exists() else ""
        return p.returncode, md, p.stdout + p.stderr

    # 1
    def test_fixture_is_run1s_code36(self):
        """The work folder holds what run 1 found in code36: the same server bytes and the same package files."""
        self.assertEqual(self.server36.stat().st_size, RUN1_CODE36["server_bytes"])
        self.assertEqual(sha256(self.server36), RUN1_CODE36["server_sha256"])
        self.assertEqual(self.server_cur.stat().st_size, RUN1_CURRENT["server_bytes"])
        self.assertTrue(sha256(self.server_cur).startswith(RUN1_CURRENT["server_sha16"]))
        pkg = self.T / "py36" / "python" / "battle_city_bench"
        mine = {str(p.relative_to(self.T / "py36")): sha256(p) for p in pkg.rglob("*") if p.is_file()}
        self.assertEqual(len(mine), RUN1_CODE36["package_files"])
        if not (RUN1 / "code_hashes.tsv").exists():
            self.skipTest("run 1's outputs are not here; the constants above are its values")
        with open(RUN1 / "code_hashes.tsv", newline="") as f:
            rec = {r["file"]: r for r in csv.DictReader(f, delimiter="\t") if r["code"] == "duke:code36"}
        self.assertEqual({k: v["sha256"] for k, v in rec.items() if k.startswith("python/")}, mine)
        srv = [v for k, v in rec.items() if k.startswith("server.mjs")]
        self.assertEqual([(int(srv[0]["bytes"]), srv[0]["sha256"])],
                         [(RUN1_CODE36["server_bytes"], RUN1_CODE36["server_sha256"])])
        md = (RUN1 / "code_check.md").read_text()
        self.assertIn(f"- duke:code36: COMMIT file says '{RUN1_CODE36['commit_text']}', expected a05279c", md)
        self.assertIn("**STOP: 1 mismatches (below). No replay starts.**", md)

    def test_run1_facts_pass_with_the_corrected_value(self):
        self.assertEqual(code_check.DUKE["code36"]["commit"], ("01fb61e",))
        rc, md, out = self.check(self.work(RUN1_CODE36["commit_text"]))
        self.assertEqual(rc, 0, md + out)
        self.assertIn("**PASS: every code is what the records say.**", md)
        self.assertIn("| duke:code36 | 259713 bytes, 4596c5aca704455d...; COMMIT 01fb61e | "
                      "259713 bytes, 4596c5aca704455d...; COMMIT 01fb61e | 20 files | duke/code36/env/dist/server.mjs |", md)
        self.assertTrue(out.rstrip().endswith("code check: 2 codes, PASS"), out)

    # 2
    def test_a_planted_wrong_commit_still_stops(self):
        for text in ("a05279c", "deadbee", "01fb61f", None):
            with self.subTest(commit_file=text):
                rc, md, out = self.check(self.work(text))
                self.assertEqual(rc, 1, md)
                self.assertIn(f"- duke:code36: COMMIT file says {text!r}, expected 01fb61e", md)
                self.assertIn("**STOP: 1 mismatches (below). No replay starts.**", md)
                self.assertTrue(out.rstrip().endswith("code check: 2 codes, STOP: 1 mismatches"), out)

    def test_a_planted_server_change_stops(self):
        W = self.work()
        with open(W / "duke" / "code36" / "env" / "dist" / "server.mjs", "ab") as f:
            f.write(b"\n")
        rc, md, _ = self.check(W)
        self.assertEqual(rc, 1)
        self.assertIn("- duke:code36: server 259714 bytes", md)

    # 3
    def test_the_old_map_text_stops(self):
        W = self.work()
        old = CMAP.read_text(encoding="utf-8")
        self.assertEqual(old.count("COMMIT '01fb61e'"), 1)
        planted = W / "code_map.tsv"
        planted.write_text(old.replace("COMMIT '01fb61e'", "COMMIT 'a05279c'"), encoding="utf-8")
        rc, md, _ = self.check(W, planted)
        self.assertEqual(rc, 1)
        self.assertIn("- code_map.tsv and this tool disagree for code36: COMMIT 'a05279c'", md)
        self.assertIn("STOP: 1 mismatches", md)

    # 4
    def test_expected_values_equal_each_folders_job_log(self):
        seen = set()
        for folder, archive, member, step in JOB_LOGS:
            with self.subTest(folder=folder, log=member):
                if archive:
                    with tarfile.open(REPO / "results" / archive, "r:xz") as t:
                        text = t.extractfile(member).read().decode("utf-8", "replace")
                else:
                    text = (REPO / "results" / member).read_text(encoding="utf-8", errors="replace")
                hits = LOGGED.findall(text)
                self.assertTrue(any(s == step for s, _, _ in hits), hits)
                self.assertEqual(len({(c, h) for _, c, h in hits}), 1, hits)  # one code and one server in the whole log
                _, commit, sha16 = hits[0]
                e = code_check.DUKE[folder]
                self.assertEqual(e["sha16"], sha16)
                if "commit" in e:
                    self.assertIn(commit, e["commit"])
                seen.add(folder)
        self.assertEqual(seen, {f for f, e in code_check.DUKE.items() if "sha16" in e})

    def test_code_map_texts_name_the_logged_commits(self):
        with open(CMAP, newline="", encoding="utf-8") as f:
            rows = {r["code"]: r["must_find_before_pass_1"] for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
                    if r["code_kind"] == "duke-folder" and not r["must_find_before_pass_1"].startswith("as the row above")}
        for folder, want in (("code36", {"01fb61e"}), ("code37", {"1902d15"}), ("code38", {"6239dca", "a7f85e0"}),
                             ("code42", {"2e93407"})):
            with self.subTest(folder=folder):
                self.assertEqual(set(re.findall(r"'([0-9a-f]{7})'", rows[folder])), want)
                self.assertEqual(set(code_check.DUKE[folder]["commit"]), want)

    # 5
    def test_duke_manifest(self):
        duke = os.environ.get("A2_DUKE_DIR")
        if not duke:
            self.skipTest("A2_DUKE_DIR not set (the folder with the Duke archive's manifest-all.tsv.gz)")
        raw = Path(duke, "manifest-all.tsv.gz").read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), MANIFEST_SHA)
        m = {}
        with gzip.open(io.BytesIO(raw), "rt", encoding="utf-8", errors="replace") as f:
            for line in f:
                t, size, mtime, path = line.rstrip("\n").split("\t", 3)
                m[path] = (t, int(size), float(mtime))
        for folder, e in code_check.DUKE.items():
            with self.subTest(folder=folder):
                server = folder + "/env/dist/server.mjs"
                if m.get(folder + "/env", ("",))[0] == "l":  # model-vs-script-2026-11-14/env -> ../moments-2026-11-11/env
                    server = "moments-2026-11-11/env/dist/server.mjs"
                self.assertEqual(m[server][:2], ("f", e["bytes"]))
                if "commit" in e:
                    self.assertEqual(m[folder + "/COMMIT"][:2], ("f", 8))
        t_commit = {c: int(git("log", "-1", "--format=%ct", c).decode()) for c in ("01fb61e", "a05279c")}
        written = m["code36/COMMIT"][2]
        self.assertTrue(t_commit["01fb61e"] <= written < t_commit["a05279c"], (t_commit, written))


if __name__ == "__main__":
    unittest.main()
