from __future__ import annotations

from minichat.model.dialogpt_backend import DialoGPTBackend


class BackendFactory:
    """Factory class for creating backend instances.

    This class can later be extended to return different backend
    implementations (e.g., OpenAI, HuggingFace, or mock backends for testing).

    Example:
        backend = BackendFactory.create("DialoGPT-medium")
        print(backend.name)
    """

    @staticmethod
    def create(name: str = "DialoGPT-medium") -> DialoGPTBackend:
        """Return a backend instance based on the given name.

        Args:
            name: The backend identifier. Currently only 'DialoGPT-medium'
                is supported.

        Returns:
            An initialized backend instance.

        Raises:
            ValueError: If the backend name is not supported.
        """
        if name.lower() == "dialogpt-medium":
            return DialoGPTBackend("microsoft/DialoGPT-medium")

        raise ValueError(f"Unsupported backend: {name}")
