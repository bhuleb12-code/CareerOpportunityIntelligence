from typing import List
from .base import JobConnector
from models.job import Job


class BoardConnector(JobConnector):
    """Connector for employer job-board platforms."""

    def __init__(self, source_config: dict):
        self.source_config = source_config

    @property
    def name(self) -> str:
        return self.source_config['name']

    def search(self, keywords: str, location: str, limit: int = 20) -> List[Job]:
        raise NotImplementedError('Board-specific implementation will be added later.')
