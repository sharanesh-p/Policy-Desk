"""Small port interfaces that decouple core services from external model adapters."""

from typing import Protocol

from app.domain import Completion


class ChatModel(Protocol):
    """Text generation port implemented by all LLM adapters."""

    name: str

    def complete(self, system: str, user: str) -> Completion: ...


class Embedder(Protocol):
    """Vector embedding port implemented by all embedding adapters."""

    name: str
    min_similarity: float

    def embed(self, texts: list[str], kind: str) -> list[list[float]]: ...
