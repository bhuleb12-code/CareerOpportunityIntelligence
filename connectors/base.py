from abc import ABC, abstractmethod
from typing import List

from models.job import Job


class JobConnector(ABC):
    """Common interface for every JobHunter-AI job source."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Return the source name."""
        raise NotImplementedError

    @abstractmethod
    def search(self, keywords: str, location: str, limit: int = 20) -> List[Job]:
        """Search the source and return normalized Job objects."""
        raise NotImplementedError
