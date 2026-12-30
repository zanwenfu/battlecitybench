"""Gate before the gpt-6-luna games: the warm-up game must have answered at least 4 times with no unusable reply,
and 125 games at the measured cost per answer must fit the $30 cap. Prints what the endpoint reported."""
import glob, json, sys
turns = [r for p in glob.glob("${BCB_WORK}/warm3/*.jsonl") for r in map(json.loads, open(p)) if r["type"] == "turn"]
bad = [t["decision"]["error"][:120] for t in turns if t["decision"].get("error")]
later = turns[1:]
per = sum(t.get("cost_usd") or 0 for t in later) / max(1, len(later))
u = [t["decision"].get("usage") or {} for t in later]
mean = lambda k: sum(x.get(k, 0) for x in u) / max(1, len(u))
projected = per * 140 * 125
print(f"luna warm-up: {len(turns)} answers, unusable {bad or 'none'}, served model {turns[0]['decision'].get('model') if turns else None}, "
      f"{sum(t['decision']['latency_s'] for t in later) / max(1, len(later)):.1f} s an answer, tokens in/cached/out "
      f"{mean('input_tokens'):.0f}/{mean('cache_read_input_tokens'):.0f}/{mean('output_tokens'):.0f}, ${per:.5f} an answer, "
      f"projected 125 games ${projected:.2f} (cap $30)")
sys.exit(0 if len(turns) >= 4 and not bad and projected <= 30 else 1)
