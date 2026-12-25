"""Per-session sliding-window conversation memory for AVA."""

from __future__ import annotations

from collections import defaultdict

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage


class SessionMemoryStore:
    """In-memory per-session conversation history with window trimming."""

    def __init__(self, max_messages: int = 20) -> None:
        self.max_messages = max_messages
        self._store: dict[str, list[BaseMessage]] = defaultdict(list)

    def get_history(self, session_id: str) -> list[BaseMessage]:
        return list(self._store[session_id])

    def append_user(self, session_id: str, content: str) -> None:
        self._store[session_id].append(HumanMessage(content=content))
        self._trim(session_id)

    def append_assistant(self, session_id: str, content: str) -> None:
        self._store[session_id].append(AIMessage(content=content))
        self._trim(session_id)

    def clear(self, session_id: str) -> None:
        self._store.pop(session_id, None)

    def _trim(self, session_id: str) -> None:
        msgs = self._store[session_id]
        if len(msgs) > self.max_messages:
            self._store[session_id] = msgs[-self.max_messages :]


_memory_store = SessionMemoryStore()


def get_memory_store(max_messages: int = 20) -> SessionMemoryStore:
    _memory_store.max_messages = max_messages
    return _memory_store

