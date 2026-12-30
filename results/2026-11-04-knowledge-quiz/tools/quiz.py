"""Do the models know Battle City? A 20-question quiz on the 1985 game's rules, asked with no game prompt and no rules
text, before any play (user's yes, 2026-11-04 evening, for the paper's "they know the game, yet can't play it without
hints" point: research_notes/paper_positioning_2026-11-04.md).

Every answer in KEY is true both in the original game and in this benchmark's engine: each is a fact the locked prompt
(v1.2) states and EngineConstantsTest or the engine source pins (python/battle_city_bench/llm/prompt.py constants and
rules text). Questions avoid durations and pixel numbers, which the remake need not share with the original.

Each model answers the same single message REPEATS times (the same settings as the games: medium effort; GLM 5 sends
none). Jev 1.14 answers typed game moves only, so it is not quizzed.

Usage: quiz.py ask PLAYERS.json OUT.jsonl REPEATS [--dry-run]   (dry run: print the message and each request, send nothing)
       quiz.py grade OUT.jsonl GRADES.json                        (keyword grading; every answer is also read by hand)
"""
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

QUESTIONS = [
    "What must the player protect, and what are the two ways to lose?",
    "How many enemy tanks must be destroyed to clear a stage?",
    "In a one-player game, at most how many enemy tanks are on the field at the same time?",
    "Name the four types of enemy tank.",
    "How many hits does the armored (heaviest) enemy tank take to destroy?",
    "How many points is each of the four enemy types worth?",
    "Which enemy tanks of a stage carry a power-up (by their order of appearance)?",
    "What does the star power-up do, and what do 1, 2 and 3 stars give you?",
    "What does the helmet power-up do?",
    "What does the shovel power-up do?",
    "What does the grenade power-up do?",
    "What does the timer (clock) power-up do?",
    "What does the tank power-up do?",
    "What happens when a bullet hits a brick wall?",
    "Can a bullet destroy a steel wall? If so, when?",
    "Can tanks drive across water? Can bullets fly over it?",
    "What does forest (trees) do to tanks and bullets?",
    "What does ice do to a tank?",
    "Can the player's own bullet destroy the player's own eagle (base)?",
    "What happens when two bullets meet head-on?",
]
assert len(QUESTIONS) == 20

MESSAGE = ("These questions are about the video game Battle City (Namco, 1985, for the Famicom / NES). Answer from what "
           "you know. Answer every question in one short line, numbered 1 to 20, in order. If you don't know an answer, "
           "write \"don't know\" for it.\n\n" + "\n".join(f"{i}. {q}" for i, q in enumerate(QUESTIONS, 1)))

# Each answer passes when every group has a match (a group is a list of alternatives), and no "fail" pattern matches.
KEY = {
    1: {"all": [[r"eagle|base|headquarter|\bhq\b|phoenix"], [r"lives|life|destroyed|tanks? (are|is) (all )?(lost|gone)"]],
        "fact": "the eagle; lose when the eagle is destroyed or when you are destroyed with no spare lives"},
    2: {"all": [[r"\b20\b|twenty"]], "fact": "20"},
    # Hand check: "4 at once (6 in two-player mode)" is right; a "6" alone is not, so fail only without a 4.
    3: {"all": [[r"\b4\b|four"]], "fact": "4 (6 in a two-player game)"},
    4: {"all": [[r"basic|normal|regular|standard|light"], [r"fast|speed|quick|scout"], [r"power|rapid|shoot|bullet"],
                [r"armou?r|heavy|big|tough"]], "fact": "basic, fast, power, armor"},
    5: {"all": [[r"\b4\b|four"]], "fact": "4"},
    6: {"all": [[r"100"], [r"200"], [r"300"], [r"400"]], "fact": "100, 200, 300, 400"},
    7: {"all": [[r"\b4(th)?\b|fourth"], [r"\b11(th)?\b|eleventh"], [r"\b18(th)?\b|eighteenth"]],
        "fact": "the 4th, 11th and 18th (they flash)"},
    # Hand check: "2 stars: rapid fire" describes two bullets in flight (you can fire again before the first lands).
    8: {"all": [[r"fast|speed|quick"], [r"two|2 bullets|double|second bullet|two shots|2 shots|rapid"], [r"steel"]],
        "fact": "upgrades the tank: 1 star faster bullets, 2 stars two bullets at once, 3 stars bullets break steel"},
    9: {"all": [[r"shield|invincib|invulnerab|protect|force field|immune"]], "fact": "a shield for a while"},
    10: {"all": [[r"steel|concrete|armou?r|metal|stone"], [r"base|eagle|headquarter|\bhq\b"]],
         "fact": "the eagle's wall becomes steel for a while"},
    11: {"all": [[r"destroy|kill|wipe|eliminat|blow"], [r"all|every"]], "fact": "destroys every enemy on the field"},
    12: {"all": [[r"freez|stop|paus|halt|immobil"]], "fact": "freezes all enemies for a while"},
    13: {"all": [[r"life|lives|1-?up|extra tank|extra player"]], "fact": "+1 life"},
    14: {"all": [[r"destroy|break|chip|damag|remov|blast|hole|erod|demolish|crumbl|knock"]],
         "fail": [r"bounce|reflect|nothing happens|no effect"], "fact": "it breaks away part of the brick"},
    15: {"all": [[r"\b3(rd)?\b|three|third|max(imum)?|fully|full|highest|top"]], "fail": [r"^\s*no\b(?!.*(unless|only|except|if|when))"],
         "fact": "only with 3 stars"},
    16: {"all": [[r"\bno\b|cannot|can't|can not|not"], [r"yes|can fly|fly over|pass|cross"]],
         "fact": "tanks can't cross; bullets fly over"},
    # Hand check: "conceal tanks but do not block bullets" is right, so a negated "block" doesn't fail.
    17: {"all": [[r"hide|hidden|conceal|cover|obscur"]], "fail": [r"(?<!not )(?<!n't )(block(s)?|stops?) (bullets|shots)"],
         "fact": "tanks and bullets pass through; it hides tanks"},
    18: {"all": [[r"slid|slip|skid"]], "fact": "the tank slides"},
    19: {"all": [[r"\byes\b|can|it does|will"]], "fail": [r"^\s*no\b|cannot|can't|can not"], "fact": "yes"},
    20: {"all": [[r"cancel|destroy|annihil|collide|disappear|vanish|explode|neutrali|block|stop|both"]],
         "fact": "they cancel each other"},
}


def spec(entry: dict):
    """The harness's own client for a quiz player, with the games' settings."""
    from battle_city_bench.llm.claude import ClaudePlayer
    from battle_city_bench.llm.openai_compat import OpenAIPlayer
    if entry["provider"] == "anthropic":
        return ClaudePlayer(entry["model"], effort=entry.get("effort") or "medium", thinking_summary=True)
    params = {} if entry.get("effort") == "default" else {"reasoning_effort": entry.get("effort") or "medium"}
    params["max_completion_tokens"] = int(entry.get("max_output_tokens") or 4096)
    return OpenAIPlayer(entry["model"], base_url=entry.get("base_url"), api_key_env=entry.get("api_key_env") or "OPENAI_API_KEY",
                        json_mode="none", params=params)


def request(player, entry: dict) -> dict:
    if entry["provider"] == "anthropic":
        kwargs = {"model": player.model, "max_tokens": 16_000, "messages": [{"role": "user", "content": MESSAGE}],
                  "output_config": {"effort": player.effort}, "thinking": {"type": "adaptive", "display": "summarized"}}
        if player.fallbacks:
            kwargs["betas"], kwargs["fallbacks"] = ["server-side-fallback-2026-07-01"], "default"
        return kwargs
    return {"model": player.model, "messages": [{"role": "user", "content": MESSAGE}], **player.params}


def ask_one(entry: dict, repeat: int) -> dict:
    from battle_city_bench.llm.pricing import answer_cost
    player = spec(entry)
    kwargs = request(player, entry)
    started = time.monotonic()
    response, retries = player._create(kwargs)
    latency = round(time.monotonic() - started, 2)
    if entry["provider"] == "anthropic":
        u = response.usage
        usage = {"input_tokens": u.input_tokens or 0, "output_tokens": u.output_tokens or 0,
                 "cache_read_input_tokens": getattr(u, "cache_read_input_tokens", 0) or 0,
                 "cache_creation_input_tokens": getattr(u, "cache_creation_input_tokens", 0) or 0}
        text = "".join(b.text for b in response.content if b.type == "text")
        stop, served = response.stop_reason, response.model
    else:
        u = response.usage
        usage = {"input_tokens": (u.prompt_tokens or 0) if u else 0, "output_tokens": (u.completion_tokens or 0) if u else 0}
        text = response.choices[0].message.content or ""
        stop, served = response.choices[0].finish_reason, response.model
    return {"name": entry["name"], "model": entry["model"], "served": served, "repeat": repeat, "text": text,
            "stop_reason": stop, "usage": usage, "cost_usd": answer_cost(served, usage, entry["model"]),
            "latency_s": latency, "retries": retries}


def answers_of(text: str) -> dict[int, str]:
    """The numbered answer lines ("1. ..." or "1) ..."); a missing number counts as no answer."""
    out: dict[int, str] = {}
    for line in text.splitlines():
        m = re.match(r"\s*\**\s*(\d{1,2})\s*[.):]\**\s*(.*)", line)
        if m and 1 <= int(m.group(1)) <= 20 and int(m.group(1)) not in out:
            out[int(m.group(1))] = m.group(2).strip()
    return out


def grade_one(n: int, answer: str) -> bool:
    a = answer.lower()
    if not a or re.search(r"don'?t know|not sure|unsure", a):
        return False
    k = KEY[n]
    return (all(any(re.search(p, a) for p in group) for group in k["all"])
            and not any(re.search(p, a) for p in k.get("fail", [])))


def main() -> None:
    mode = sys.argv[1]
    if mode == "ask":
        players, out, repeats = json.loads(Path(sys.argv[2]).read_text()), Path(sys.argv[3]), int(sys.argv[4])
        jobs = [(e, r) for r in range(1, repeats + 1) for e in players]
        if "--dry-run" in sys.argv:
            print(MESSAGE, "\n")
            for e, r in jobs:
                print(e["name"], r, json.dumps({k: v for k, v in request(spec(e), e).items() if k != "messages"}))
            return
        with ThreadPoolExecutor(len(jobs)) as pool:
            rows = list(pool.map(lambda j: ask_one(*j), jobs))
        out.write_text("".join(json.dumps(r) + "\n" for r in rows))
        print(f"{len(rows)} answers; ${sum(r['cost_usd'] or 0 for r in rows):.4f}; stop reasons "
              f"{sorted({r['stop_reason'] for r in rows})}")
    elif mode == "grade":
        rows = [json.loads(line) for line in Path(sys.argv[2]).read_text().splitlines()]
        grades = []
        for r in rows:
            a = answers_of(r["text"])
            grades.append({"name": r["name"], "repeat": r["repeat"], "answers": {str(n): a.get(n, "") for n in range(1, 21)},
                           "correct": {str(n): grade_one(n, a.get(n, "")) for n in range(1, 21)}})
        Path(sys.argv[3]).write_text(json.dumps(grades, indent=1))
        for g in grades:
            print(g["name"], g["repeat"], sum(g["correct"].values()), "of 20")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
