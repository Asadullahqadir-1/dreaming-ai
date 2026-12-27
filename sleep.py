"""One night: replay the day, forget, dream."""
import random
import re

from memory import Memory, search, show, words
from model import TEXT, many, one_of, shape

PLACES = ["kitchen", "bedroom", "cafe", "street", "mountains", "river", "sky", "forest"]
THINGS = ["cat", "cake", "cup", "key", "clock", "flower", "person", "phone", "truck", "door", "moon", "bird", "house",
          "tree", "book", "coin", "lamp", "fridge", "bus", "umbrella", "chair", "plate", "bell", "frog"]
MOODS = ["calm", "strange", "happy", "scary"]

REPLAY = """You are the memory of an assistant. It is night. You replay what Zara said today and write down what is worth keeping.
Rules:
- Write short facts that can be understood alone. Use names, never "she", "it" or "today".
- One fact for one thing. Join lines about the same thing into one fact.
- Give the ids of all lines that a fact comes from.
- If a line of today changes an older fact, write the new fact and put the id of the older fact in "replaces".
- Leave out small talk that will never matter again.
- Never add anything that is not in the lines."""

DREAM = """You are the dreaming mind of an assistant. In a dream, memories from different days meet.
First look for something NEW that follows when you put these memories together: a cause, a clash, a danger, a repeated pattern or a sum.
Write it in "idea" as one clear sentence with names. If nothing new follows, leave "idea" empty.
Give the ids of the memories that the idea comes from.
Then describe the dream as a short, strange picture made of the same memories."""

CHECK = """You check ideas from a dream. You get memories and one idea.
Say "yes" only if the memories show that the idea is true. Say "no" if it is a guess, wrong, or only repeats one memory."""

REPLAY_SHAPE = shape(facts=many(shape(text=TEXT, sources=many(TEXT, 6), replaces=many(TEXT, 3)), 10))
DREAM_SHAPE = shape(idea=TEXT, sources=many(TEXT, 5), title=TEXT, story=TEXT, place=one_of(*PLACES),
                    things=many(one_of(*THINGS), 5), mood=one_of(*MOODS))
CHECK_SHAPE = shape(reason=TEXT, verdict=one_of("yes", "no"))


def ids(listed, known: dict) -> list[str]:
    return list(dict.fromkeys(i for i in (str(x).strip("[] ") for x in listed) if i in known))


def invented(text: str, sources: list[Memory]) -> bool:
    """True if the text has a name that none of its sources has. Small models like to make things up."""
    seen = " ".join(memory.text for memory in sources).lower() + " zara"
    names = re.findall(r"(?<![.!?] )(?<!^)\b[A-Z][a-z]+", text)
    return any(name.lower() not in seen for name in names)


def replay(model, memories: dict[str, Memory], day: int, size: int = 6) -> int:
    """Turn the notes of the day into facts. Notes that became a fact, and facts that are out of date, are let go."""
    today = [m for m in memories.values() if m.kind == "note" and m.day == day and not m.gone]
    made = 0
    for start in range(0, len(today), size):
        lines = today[start:start + size]
        facts = [m for m in memories.values() if m.kind == "fact" and not m.gone]
        older = search(" ".join(m.text for m in lines), facts, 8)
        reply = model.ask(REPLAY, f"Older facts:\n{show(older, True) or 'none'}\n\nLines of today, day {day}:\n{show(lines, True)}",
                          REPLAY_SHAPE, 900)
        for fact in (reply or {}).get("facts") or []:
            known = {m.id: m for m in lines + older}
            text = str(fact.get("text") or "").strip()
            sources = ids(fact.get("sources") or [], known)
            replaced = [i for i in ids(fact.get("replaces") or [], known) if known[i].kind == "fact"]
            origin = [known[i] for i in dict.fromkeys(sources + replaced)]
            if not text or not any(m.kind == "note" for m in origin) or invented(text, origin):
                continue
            made += 1
            new = Memory(f"f{sum(m.kind == 'fact' for m in memories.values()) + 1}", day, text, "fact", [m.id for m in origin])
            memories[new.id] = new
            for memory in origin:
                if memory.kind == "note":
                    memory.gone = memory.gone or f"became {new.id}"
                elif memory.id in replaced:
                    memory.gone = f"replaced by {new.id}"
    return made


def forget(memories: dict[str, Memory], day: int, keep_days: int = 2) -> int:
    """Notes that no night found worth keeping fade away after two days."""
    faded = [m for m in memories.values() if m.kind == "note" and not m.gone and m.day <= day - keep_days]
    for memory in faded:
        memory.gone = "faded"
    return len(faded)


def related(memories: dict[str, Memory], day: int, used: set, rng: random.Random) -> list[Memory]:
    """A memory of today and up to four from the past that share a word with it."""
    alive = [m for m in memories.values() if m.kind != "idea" and not m.gone]
    fresh = [m for m in alive if m.day == day and m.id not in used] or [m for m in alive if m.id not in used]
    rng.shuffle(fresh)
    best: list[Memory] = []
    for seed in fresh:
        others = [m for m in alive if m.id != seed.id and set(words(m.text)) & set(words(seed.text))]
        others = search(seed.text, others, 4)
        if len(others) + 1 > len(best):
            best = [seed] + others
        if len(best) == 5:
            break
    return best


def dream(model, memories: dict[str, Memory], day: int, used: set, rng: random.Random) -> dict | None:
    """Let memories meet. An idea is kept only if a second look says that it is really true."""
    group = related(memories, day, used, rng)
    if len(group) < 2:
        return None
    used.add(group[0].id)
    reply = model.ask(DREAM, "Memories:\n" + show(group, True), DREAM_SHAPE, 700)
    if not reply:
        return None
    known = {m.id: m for m in group}
    idea, sources = str(reply["idea"]).strip(), ids(reply["sources"], known)
    kept, why = False, "no idea"
    if idea:
        if invented(idea, group):
            why = "names something nobody mentioned"
        elif len(sources) < 2:
            why = "comes from one memory only"
        else:
            second = model.ask(CHECK, f"Memories:\n{show([known[i] for i in sources])}\n\nIdea: {idea}", CHECK_SHAPE, 250)
            kept = bool(second) and second["verdict"] == "yes"
            why = str(second["reason"]) if second else "the check gave no answer"
    if kept:
        new = Memory(f"i{sum(m.kind == 'idea' for m in memories.values()) + 1}", day, idea, "idea", sources)
        memories[new.id] = new
    return {"night": day, "from": [m.id for m in group], "idea": idea, "kept": kept, "why": why,
            **{name: reply[name] for name in ("title", "story", "place", "things", "mood")}}


def night(model, memories: dict[str, Memory], day: int, dreams: int = 3) -> dict:
    facts = replay(model, memories, day)
    faded = forget(memories, day)
    rng, used, seen = random.Random(day), set(), []
    for _ in range(dreams):
        result = dream(model, memories, day, used, rng)
        if result:
            seen.append(result)
    return {"day": day, "facts": facts, "faded": faded, "dreams": seen,
            "alive": sum(not m.gone for m in memories.values())}
