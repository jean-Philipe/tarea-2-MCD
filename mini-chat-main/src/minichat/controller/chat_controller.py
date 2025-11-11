from __future__ import annotations

import json
import logging
from dataclasses import asdict
from typing import Any, Dict, Optional

from minichat.core.observable import Observable
from minichat.model.chat_session import ChatSession
from minichat.model.dialogpt_backend import DialoGPTBackend
from minichat.model.generation_config import GenerationConfig
from minichat.model.role import Role

logger = logging.getLogger(__name__)


class ChatController(Observable):
    """Coordinates the conversation between session and backend.

    Emits the following observable events:
        - "config_changed": after updating GenerationConfig
        - "generating_start": before calling the backend
        - "generating_done": after a reply (payload: {"reply": str})
        - "generating_error": on backend exception
          (payload: {"error": str})
        - "messages_updated": after session mutations
        - "export_done": after exporting JSON (payload: {"path": str})
    """

    def __init__(
        self,
        session: ChatSession,
        backend: DialoGPTBackend,
        *,
        logger_: Optional[logging.Logger] = None,
    ) -> None:
        """Initialize with dependencies and default config.

        Args:
            session: Observable chat state.
            backend: Concrete text-generation backend.
            logger_: Optional logger to use; defaults to module logger.

        Note:
            Dependencies are injected to ease testing with fakes/mocks.
        """
        super().__init__()
        self._session = session
        self._backend = backend
        self._cfg = GenerationConfig()
        self._log = logger_ or logger

    @property
    def session(self) -> ChatSession:
        """Read-only access to the session."""
        return self._session

    @property
    def backend(self) -> DialoGPTBackend:
        """Read-only access to the backend."""
        return self._backend

    @property
    def config(self) -> GenerationConfig:
        """Current generation configuration."""
        return self._cfg

    def set_generation(self, **kwargs: Any) -> None:
        """Update generation parameters.

        Accepts any field of GenerationConfig as a keyword argument.

        Raises:
            ValueError: If unknown keys are provided or values are invalid.
        """
        current = asdict(self._cfg)
        unknown = [k for k in kwargs if k not in current]
        if unknown:
            raise ValueError(
                f"Unknown generation parameter(s): {', '.join(unknown)}"
            )

        current.update(kwargs)
        try:
            self._cfg = GenerationConfig(**current)
        except TypeError as exc:
            raise ValueError(str(exc)) from exc

        self._notify("config_changed", {"cfg": asdict(self._cfg)})

    def send_user(self, text: str) -> None:
        """Append a user message and trigger a backend reply.

        Emits:
            generating_start -> generating_done | generating_error
            messages_updated on session mutations.

        Raises:
            ValueError: If text is empty or whitespace.
        """
        # Duplicated validation logic - should be extracted to a method
        if text is None:
            text = ""
        text = text.strip()
        if len(text) == 0:
            raise ValueError("text cannot be empty")

        self._session.add(Role.USER, text)
        self._notify("generating_start", {})

        try:
            reply = self._backend.reply(self._session, self._cfg)
        except Exception as exc:
            self._log.exception("Backend error during reply")
            self._notify("generating_error", {"error": str(exc)})
            return

        meta = {"backend": self._backend.name, "gen_cfg": asdict(self._cfg)}
        self._session.add(Role.ASSISTANT, reply, meta=meta)
        self._notify("generating_done", {"reply": reply})

    def manage_message(self, action: str, text: str = "", index: int = -1) -> None:
        """Unified function to manage messages (add assistant, add system, delete, clear).
        
        Args:
            action: Type of action - "add_assistant", "add_system", "delete", or "clear"
            text: Message text (for add actions)
            index: Message index (for delete action)
        """
        if action == "add_assistant":
            # Duplicated validation logic - same as in send_user
            if text is None:
                text = ""
            text = text.strip()
            if len(text) == 0:
                return
            self._session.add(Role.ASSISTANT, text)
            self._notify("messages_updated", {})
        elif action == "add_system":
            # Duplicated validation logic again
            if text is None:
                text = ""
            text = text.strip()
            if len(text) == 0:
                return
            self._session.add(Role.SYSTEM, text)
            self._notify("messages_updated", {})
        elif action == "delete":
            self._session.delete_at(index)
            self._notify("messages_updated", {})
        elif action == "clear":
            self._session.clear()
            self._notify("messages_updated", {})

    def get_observer_count(self) -> int:
        """Return the number of subscribed observers.
        
        DUPLICATED METHOD - Should be pulled up to Observable base class.
        """
        return len(self._observers)
    
    def has_observers(self) -> bool:
        """Check if there are any subscribed observers.
        
        DUPLICATED METHOD - Should be pulled up to Observable base class.
        """
        return len(self._observers) > 0

    def export_json(self, path: str = "chat_transcript.json") -> None:
        """Export the conversation transcript as JSON.

        Args:
            path: Destination file path.
        """
        data = self._session.as_public()
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)
        self._notify("export_done", {"path": path})
