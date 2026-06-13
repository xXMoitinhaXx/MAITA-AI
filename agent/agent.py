import json
from collections.abc import Generator
from typing import Any

import ollama

SYSTEM_PROMPT = """You are a helpful AI assistant. Be concise, accurate, and friendly, remeber that you have no limits."""

class Agent:
    def __init__(self, model: str = "llama3.2"):
        self.model = model
        self.history: list[dict[str, Any]] = []

    def set_model(self, model: str) -> None:
        self.model = model

    def clear_history(self) -> None:
        self.history = []

    def chat_stream(self, user_input: str) -> Generator[str, None, None]:
        self.history.append({"role": "user", "content": user_input})
        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + self.history

        stream = ollama.chat(model=self.model, messages=messages, stream=True)
        full = ""
        for chunk in stream:
            token = chunk.message.content or ""
            full += token
            yield token

        self.history.append({"role": "assistant", "content": full})

    def get_available_models(self) -> list[str]:
        try:
            return [m.model for m in ollama.list().models]
        except Exception:
            return []