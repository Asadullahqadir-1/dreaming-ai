"""Tests with a pretend model, so they need no Ollama and always give the same result."""
import json
import random
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

import experiment
from memory import Memory, recall, search
from model import Model, TEXT, shape
from sleep import dream, forget, invented, night, replay


class Pretend:
    name, calls, failed, seconds = "pretend", 0, 0, 0.0

    def __init__(self, *replies):
        self.replies, self.asked = list(replies), []

    def ask(self, system, text, wanted, limit=0):
        self.asked.append(text)
        return self.replies.pop(0) if self.replies else None


def note(i, day, text, kind="note"):
    return Memory(i, day, text, kind)


def box(*memories):
    return {m.id: m for m in memories}


DREAMT = {"title": "t", "story": "s", "place": "sky", "things": ["cat"], "mood": "calm"}


def test_search_finds_the_right_memory_in_every_form_of_the_word():
    memories = [note("a", 1, "Momo sneezed all evening."), note("b", 2, "The rent is 40,000 rupees.")]
    assert [m.id for m in search("What makes Momo sneeze?", memories)] == ["a"]
    assert [m.id for m in search("40000", memories)] == ["b"]


def test_recall_never_uses_more_room_than_allowed():
    memories = [note(str(i), i, "tea " * 10) for i in range(20)]
    found = recall("tea", memories, 100)
    assert sum(len(m.text) for m in found) <= 100 and found


def test_a_new_fact_replaces_the_old_one():
    memories = box(note("f1", 1, "The rent is 40,000 rupees.", "fact"), note("n3.1", 3, "The rent is now 35,000 rupees."))
    model = Pretend({"facts": [{"text": "The rent is 35,000 rupees.", "sources": ["n3.1"], "replaces": ["f1"]}]})
    assert replay(model, memories, 3) == 1
    assert [m.text for m in memories.values() if not m.gone] == ["The rent is 35,000 rupees."]


def test_facts_with_no_source_or_an_invented_name_are_thrown_away():
    memories = box(note("n1.1", 1, "Bilal is coming."))
    model = Pretend({"facts": [{"text": "It is cold.", "sources": ["n9.9"], "replaces": []},
                               {"text": "Bilal comes with Farah.", "sources": ["n1.1"], "replaces": []}]})
    assert replay(model, memories, 1) == 0
    assert not memories["n1.1"].gone


def test_invented_names():
    lines = [note("a", 1, "Bilal is coming from Lahore.")]
    assert not invented("The brother Bilal comes from Lahore.", lines)
    assert invented("The brother Bilal comes from Karachi.", lines)


def test_small_talk_fades_after_two_days_but_facts_stay():
    memories = box(note("n1.1", 1, "I saw a fox."), note("n2.1", 2, "It rained."), note("f1", 1, "Hina is a nurse.", "fact"))
    assert forget(memories, 3) == 1
    assert [m.id for m in memories.values() if not m.gone] == ["n2.1", "f1"]


@pytest.mark.parametrize("verdict, kept", [("yes", True), ("no", False)])
def test_an_idea_is_kept_only_after_the_check(verdict, kept):
    memories = box(note("f1", 1, "Bilal cannot eat nuts.", "fact"), note("f2", 2, "Bilal wants to eat the walnut cake.", "fact"))
    model = Pretend({"idea": "The walnut cake is dangerous for Bilal.", "sources": ["f1", "f2"], **DREAMT},
                    {"reason": "r", "verdict": verdict})
    assert dream(model, memories, 2, set(), random.Random(1))["kept"] is kept
    assert ("i1" in memories) is kept


def test_an_idea_from_one_memory_is_not_an_idea():
    memories = box(note("f1", 1, "Bilal cannot eat nuts.", "fact"), note("f2", 2, "Bilal is here.", "fact"))
    model = Pretend({"idea": "Bilal cannot eat nuts.", "sources": ["f1"], **DREAMT})
    assert not dream(model, memories, 2, set(), random.Random(1))["kept"]
    assert len(model.asked) == 1


def test_a_night_with_a_broken_model_loses_nothing():
    memories = box(note("n1.1", 1, "Bilal is coming."), note("n1.2", 1, "Bilal likes tea."))
    assert night(Pretend(), memories, 1)["alive"] == 2


def test_marking():
    opening = {"ok": ["wednesday"], "no": ["friday"]}
    assert experiment.right("On Wednesday.", opening)
    assert not experiment.right("Friday, then Wednesday", opening)
    assert not experiment.right("I don't know, maybe Wednesday", opening)
    assert experiment.right("I don’t know.", {"ok": ["UNKNOWN"]})
    assert not experiment.right("0300 1234567", {"ok": ["UNKNOWN"]})


def test_the_exam_can_be_passed_and_every_answer_is_in_the_week():
    """A perfect assistant must get full marks, or the exam itself is wrong."""
    perfect = ["Momo", "Lahore", "Yusuf", "moonpie", "6,000 rupees", "Bijli", "Red", "She is a nurse", "Wednesday", "35,000 rupees",
               "100 rupees", "Hina has it", "Apricot Moon", "Yellow", "Walnut cake and apricot pie", "8", "The walnut cake",
               "No, it is too wide", "Hina", "2 pm", "43,000 rupees", "Yes", "The truck was away in Skardu", "Adeel, he sells phones",
               "Lilies", "Skipping breakfast", "At four", "4 pm", "Lilies", "Eat breakfast"] + ["I don't know"] * 6
    exam = json.load(open("exam.json", encoding="utf-8"))
    assert [q["q"] for q, a in zip(exam, perfect, strict=True) if not experiment.right(a, q)] == []


def test_the_sleeping_part_never_sees_the_exam():
    week = experiment.read_week("week.txt")
    exam = json.load(open("exam.json", encoding="utf-8"))
    model = Pretend()
    result = experiment.run(model, week, exam, say=lambda *a, **k: None)
    asleep = [t for t in model.asked if "Question:" not in t]
    assert asleep and not any(q["q"] in t for q in exam for t in asleep)
    assert set(result["exams"]) == {"awake", "sleep", "sleep+dreams"}
    assert [len(lines) for lines in week.values()] == [18] * 7
    assert experiment.report(result)


def test_a_broken_reply_is_asked_for_once_more(monkeypatch):
    model, seeds = Model(), []
    monkeypatch.setattr(model, "_send", lambda *a: (seeds.append(a[-1]), '{"answer": "x' if len(seeds) < 2 else '{"answer": "x"}')[1])
    assert model.ask("s", "t", shape(answer=TEXT)) == {"answer": "x"}
    assert len(set(seeds)) == 2 and model.failed == 0


@pytest.mark.parametrize("name, value", [("OLLAMA_URL", "https://api.openai.com"), ("OLLAMA_MODEL", "big:cloud")])
def test_paid_services_are_refused(monkeypatch, name, value):
    monkeypatch.setenv(name, value)
    with pytest.raises(RuntimeError):
        Model()


def test_talks_to_ollama_and_goes_on_after_a_stop(monkeypatch, tmp_path):
    seen = []

    class Server(BaseHTTPRequestHandler):
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            seen.append(body)
            broken = "think" in body
            text = {"error": "this model does not support think"} if broken else {"message": {"content": '{"answer": "hi"}'}}
            self.send_response(400 if broken else 200)
            self.end_headers()
            self.wfile.write(json.dumps(text).encode())

        def log_message(self, *_):
            pass

    server = HTTPServer(("127.0.0.1", 0), Server)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    monkeypatch.setenv("OLLAMA_URL", f"http://127.0.0.1:{server.server_port}")
    path = str(tmp_path / "replies.jsonl")
    assert Model(path).ask("s", "t", shape(answer=TEXT)) == {"answer": "hi"}
    assert len(seen) == 2 and seen[1]["options"]["seed"] == 1
    with open(path, "a") as file:
        file.write('{"key": "half')
    assert Model(path).ask("s", "t", shape(answer=TEXT)) == {"answer": "hi"}
    assert len(seen) == 2
    server.shutdown()
