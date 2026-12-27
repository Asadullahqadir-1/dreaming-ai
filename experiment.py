"""Does sleep make an AI smarter? The same week, the same exam, three ways to remember it.

  awake         every line is kept as it was heard
  sleep         facts made at night, without the ideas from dreams
  sleep+dreams  the same facts, and the ideas from dreams that passed the check

All three get the same questions, the same prompt and the same room for memories.
The part that sleeps never sees the exam."""
import json
import os
import re
import sys
import time

from memory import Memory, as_dict, recall, show
from model import TEXT, Model, shape
from sleep import night

HERE = os.path.dirname(os.path.abspath(__file__))
ROOM = 600  # letters of memory that may be looked at for one question
ANSWER = """You are Zara's assistant. Answer the question using only your memories.
If a memory from a later day says something different, the later day is right.
Think about what follows from the memories together. If they do not answer the question, answer exactly: I don't know.
Give a short answer."""
ANSWER_SHAPE = shape(answer=TEXT)
UNKNOWN = r"don'?t know|do not know|not know|no information|not mentioned|unknown"


def read_week(path: str) -> dict[int, list[str]]:
    days: dict[int, list[str]] = {}
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if line.startswith("=="):
            days[int(line[2:])] = []
        elif line and not line.startswith("#"):
            days[max(days)].append(line)
    return days


def right(answer: str, question: dict) -> bool:
    said = answer.lower().replace("’", "'")
    if question["ok"] == ["UNKNOWN"]:
        return bool(re.search(UNKNOWN, said))
    if re.search(UNKNOWN, said):
        return False
    return (any(re.search(p, said, re.S) for p in question["ok"])
            and not any(re.search(p, said) for p in question.get("no", [])))


def sit_exam(model, exam: list[dict], memories: list[Memory], day: int, say=print) -> list[dict]:
    answers = []
    for question in exam:
        found = recall(question["q"], memories, ROOM)
        reply = model.ask(ANSWER, f"It is day {day}.\nYour memories:\n{show(found) or 'none'}\n\nQuestion: {question['q']}",
                          ANSWER_SHAPE, 200)
        answer = str((reply or {}).get("answer") or "").strip()
        answers.append({"q": question["q"], "type": question["type"], "answer": answer,
                        "right": right(answer, question), "memories": [m.id for m in found]})
        say("." if answers[-1]["right"] else "x", end="", flush=True)
    say()
    return answers


def run(model, week: dict[int, list[str]], exam: list[dict], save=lambda result: None, say=print) -> dict:
    memories: dict[str, Memory] = {}
    heard: list[Memory] = []
    result = {"model": os.getenv("MODEL") or model.name, "seed": getattr(model, "seed", 0), "room": ROOM, "nights": [], "exams": {}}
    for day, lines in week.items():
        for number, line in enumerate(lines, 1):
            memory = Memory(f"n{day}.{number}", day, line)
            memories[memory.id] = memory
            heard.append(Memory(memory.id, day, line))
        say(f"Night {day}: sleeping ...", flush=True)
        done = night(model, memories, day)
        result["nights"].append(done)
        say(f"  {done['facts']} facts, {done['faded']} faded, {len(done['dreams'])} dreams, "
            f"{sum(d['kept'] for d in done['dreams'])} new ideas kept", flush=True)
        result["memories"] = [as_dict(m) for m in memories.values()]
        save(result)
    alive = [m for m in memories.values() if not m.gone]
    groups = {"awake": heard, "sleep": [m for m in alive if m.kind != "idea"], "sleep+dreams": alive}
    for name, group in groups.items():
        say(f"Exam, {name} ({len(group)} memories): ", end="", flush=True)
        answers = sit_exam(model, exam, group, max(week) + 1, say)
        result["exams"][name] = {"memories": len(group), "letters": sum(len(m.text) for m in group),
                                 "right": sum(a["right"] for a in answers), "of": len(answers), "answers": answers}
        save(result)
    result["calls"], result["failed_calls"] = model.calls, model.failed
    result["minutes"] = round(model.seconds / 60, 1)
    save(result)
    return result


def report(result: dict) -> str:
    kinds = list(dict.fromkeys(a["type"] for a in result["exams"]["awake"]["answers"]))
    lines = [f"{'':14}{'memories':>9}{'right':>9}" + "".join(f"{k:>9}" for k in kinds)]
    for name, exam in result["exams"].items():
        parts = [[a["right"] for a in exam["answers"] if a["type"] == kind] for kind in kinds]
        lines.append(f"{name:14}{exam['memories']:>9}{exam['right']:>6}/{exam['of']}" + "".join(f"{sum(p):>6}/{len(p)}" for p in parts))
    return "\n".join(lines)


def main() -> None:
    folder = os.path.join(HERE, "results")
    os.makedirs(folder, exist_ok=True)
    model = Model(os.path.join(folder, "replies.jsonl"))
    path = os.path.join(folder, "run.json")

    def save(result):
        with open(path + ".new", "w", encoding="utf-8") as file:
            json.dump(result, file, ensure_ascii=False, indent=1)
        os.replace(path + ".new", path)

    if sys.platform == "win32":  # do not let the computer fall asleep while the AI does
        import ctypes
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    began = time.time()
    try:
        week = read_week(os.path.join(HERE, "week.txt"))
        nights = int(os.getenv("NIGHTS") or 7)  # fewer nights are only for trying things out
        result = run(model, {day: lines for day, lines in week.items() if day <= nights},
                     [] if nights < 7 else json.load(open(os.path.join(HERE, "exam.json"), encoding="utf-8")), save)
    except (OSError, RuntimeError) as error:
        sys.exit(f"\nStopped: {error}\nOpen Ollama and start this again. It goes on where it stopped.")
    print(("\n" + report(result) if result["exams"]["awake"]["of"] else "") + f"\n\nFinished in {(time.time() - began) / 60:.0f} minutes. Saved in {path}")


if __name__ == "__main__":
    main()
