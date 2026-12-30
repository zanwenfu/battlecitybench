"""Hold (8 Nov, ~6 pm ET): the first Anthropic key is short of credit (about $130 left, the user), so the rest of this job's
games must not start on it. This runs the real check, prints its full result, and then always exits 1, so the job stops
before the rest; the rest runs in a second job on the user's second key, once this file's real results are read."""
import subprocess, sys
from pathlib import Path
real = subprocess.run([sys.executable, str(Path(__file__).with_name("gate_real.py"))] + sys.argv[1:], capture_output=True, text=True)
print(real.stdout, end="")
print(f"REAL RESULT: {'PASSED' if real.returncode == 0 else 'FAILED'} (exit {real.returncode})")
print("GATE FAILED: held on purpose (the first Anthropic key is short of credit); the rest runs in a second job")
sys.exit(1)
