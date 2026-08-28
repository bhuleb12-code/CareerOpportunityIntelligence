from typing import List
from .base import JobConnector
from models.job import Job


class SearchConnector(JobConnector):
    """Connector for sources accessed through targeted search URLs."""

    def __init__(self, source_config: dict):
        self.source_config = source_config

    @property
    def name(self) -> str:
        return self.source_config['name']

    def search(self, keywords: str, location: str, limit: int = 20) -> List[Job]:
        raise NotImplementedError('Search-link implementation will be added later.')
