"""The only place that talks to an AI model: Ollama on this computer, and nothing else.
No key is read and every other address is refused, so it can never cost money."""
import hashlib
import json
import os
import time
import urllib.error
import urllib.request
from urllib.parse import urlsplit

LOCAL = {"localhost", "127.0.0.1", "::1"}


class Model:
    """Remembers every reply on disk, so a run that was stopped goes on where it stopped."""

    def __init__(self, saved: str | None = None):
        self.url = os.getenv("OLLAMA_URL") or "http://localhost:11434"
        self.name = os.getenv("OLLAMA_MODEL") or "local-ai"
        self.seed = int(os.getenv("MODEL_SEED") or 1)  # another seed gives another run of the same week
        if urlsplit(self.url).hostname not in LOCAL:
            raise RuntimeError("OLLAMA_URL must point to this computer. Online AI services are blocked.")
        if self.name.endswith("cloud"):
            raise RuntimeError("Ollama cloud models run online. Choose one that runs on this computer.")
        self.saved, self.replies, self.think = saved, {}, True
        self.calls, self.seconds, self.failed = 0, 0.0, 0
        if saved and os.path.exists(saved):
            for line in open(saved, encoding="utf-8"):
                try:
                    entry = json.loads(line)
                    self.replies[entry["key"]] = entry
                except ValueError:  # the last line can be half written when the computer was switched off
                    pass

    def ask(self, system: str, text: str, shape: dict, limit: int = 700) -> dict | None:
        """The reply as JSON in the wanted shape, or None when the model did not manage it."""
        for again in range(2):  # a small model sometimes repeats itself without end, but hardly ever twice
            reply = self._ask(system, text, shape, limit, self.seed + 1000 * again)
            if reply is not None:
                return reply
        self.failed += 1
        return None

    def _ask(self, system, text, shape, limit, seed) -> dict | None:
        key = hashlib.sha256(json.dumps([self.name, seed, system, text, shape, limit]).encode()).hexdigest()
        entry = self.replies.get(key)
        if entry is None:
            began = time.perf_counter()
            entry = {"key": key, "text": self._send(system, text, shape, limit, seed)}
            entry["seconds"] = round(time.perf_counter() - began, 1)
            self.replies[key] = entry
            if self.saved:
                with open(self.saved, "a", encoding="utf-8") as file:
                    file.write(json.dumps(entry, ensure_ascii=False) + "\n")
        self.calls += 1
        self.seconds += entry["seconds"]
        try:
            reply = json.loads(entry["text"])
        except ValueError:
            reply = None
        if not isinstance(reply, dict) or any(name not in reply for name in shape["required"]):
            print(f"  (broken reply: {entry['text'][:300]!r} ... {entry['text'][-200:]!r})", flush=True)
            return None
        return reply

    def _send(self, system, text, shape, limit, seed):
        body = {"model": self.name, "stream": False, "format": shape,
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": text}],
                "options": {"temperature": 0.3, "seed": seed, "num_ctx": 8192, "num_predict": limit}}
        if self.think:
            body["think"] = False
        request = urllib.request.Request(self.url + "/api/chat", json.dumps(body).encode(),
                                         {"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=900) as response:
                return json.load(response)["message"]["content"]
        except urllib.error.HTTPError as error:
            message = error.read().decode("utf-8", "replace")
            if self.think and "think" in message:  # this model has no thinking to switch off
                self.think = False
                return self._send(system, text, shape, limit, seed)
            raise RuntimeError(f"Ollama says: {message[:300]}") from error


def shape(**fields) -> dict:
    return {"type": "object", "properties": fields, "required": list(fields)}


TEXT = {"type": "string"}


def many(item: dict, most: int | None = None) -> dict:
    return {"type": "array", "items": item} | ({"maxItems": most} if most else {})


def one_of(*words: str) -> dict:
    return {"type": "string", "enum": list(words)}
