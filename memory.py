"""What the AI remembers, and how it finds a memory again. Plain word search, no AI."""
import math
import re
from collections import Counter
from dataclasses import asdict, dataclass, field

STOP = set("""a an and are as at be because been but by can did do does for from had has have he her his i if in into
is it its me my not of on or our out she so than that the their them then there they this to too up us was we were what
when where which who why will with would you your every now zara""".split())


@dataclass
class Memory:
    id: str
    day: int
    text: str
    kind: str = "note"                 # note: heard while awake, fact: made asleep, idea: made in a dream
    sources: list[str] = field(default_factory=list)
    gone: str = ""                     # why it was forgotten; empty while it is still remembered


def words(text: str) -> list[str]:
    found = []
    for word in re.findall(r"[a-z]+|\d[\d,]*", text.lower()):
        word = word.replace(",", "")
        if word in STOP:
            continue
        for end in ("ing", "ies", "ed", "es", "s"):
            if word.endswith(end) and len(word) - len(end) >= 3:
                word = word[: -len(end)] + ("y" if end == "ies" else "")
                break
        found.append(word.rstrip("e") if len(word) > 3 else word)
    return found


def search(question: str, memories: list[Memory], most: int = 99) -> list[Memory]:
    """The memories that share the rarest words with the question, best first (BM25)."""
    texts = [Counter(words(memory.text)) for memory in memories]
    if not texts:
        return []
    average = sum(sum(t.values()) for t in texts) / len(texts) or 1
    seen = Counter(word for t in texts for word in t)
    scores = []
    for memory, t in zip(memories, texts):
        size, score = sum(t.values()), 0.0
        for word in set(words(question)):
            if t[word]:
                rare = math.log(1 + (len(texts) - seen[word] + 0.5) / (seen[word] + 0.5))
                score += rare * t[word] * 2.2 / (t[word] + 1.2 * (0.25 + 0.75 * size / average))
        if score > 0:
            scores.append((score, memory.day, memory))
    scores.sort(key=lambda item: (-item[0], -item[1]))
    return [memory for _, _, memory in scores[:most]]


def recall(question: str, memories: list[Memory], room: int) -> list[Memory]:
    """The best memories that fit into the room, in the order in which they happened."""
    chosen, used = [], 0
    for memory in search(question, memories):
        if used + len(memory.text) <= room:
            chosen.append(memory)
            used += len(memory.text)
    return sorted(chosen, key=lambda memory: memory.day)


def show(memories: list[Memory], with_id: bool = False) -> str:
    return "\n".join(f"{'[' + m.id + '] ' if with_id else ''}(day {m.day}) {m.text}" for m in memories)


def as_dict(memory: Memory) -> dict:
    return asdict(memory)
