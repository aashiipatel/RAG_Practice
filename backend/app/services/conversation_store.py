import json
import os
import threading
import uuid
from datetime import datetime, timezone
from typing import List, Optional


class ConversationStore:
    """
    Stores chat turns persistently and exposes a bounded recent-context window.
    We deliberately do NOT hand the full history to the LLM on every call -
    only the last `max_turns` turns are used to resolve follow-up references,
    and every answer is still re-grounded by a fresh retrieval against the
    current question (see rag_service.answer_question).
    """

    def __init__(self, path: str, max_turns: int = 6):
        self.path = path
        self.max_turns = max_turns
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self._lock = threading.Lock()
        self._turns: List[dict] = []
        self._load()

    def _load(self):
        if os.path.exists(self.path):
            with open(self.path, "r") as f:
                self._turns = json.load(f)

    def _save(self):
        tmp = self.path + ".tmp"
        with open(tmp, "w") as f:
            json.dump(self._turns, f, indent=2)
        os.replace(tmp, self.path)

    def add_turn(self, question: str, answer: str, sources: list) -> dict:
        turn = {
            "id": uuid.uuid4().hex,
            "question": question,
            "answer": answer,
            "sources": sources,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        with self._lock:
            self._turns.append(turn)
            self._save()
        return turn

    def recent_context(self) -> List[dict]:
        return self._turns[-self.max_turns:]

    def all(self) -> List[dict]:
        return list(self._turns)

    def clear(self):
        with self._lock:
            self._turns = []
            self._save()
