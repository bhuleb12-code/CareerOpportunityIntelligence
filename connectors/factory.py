import json
from pathlib import Path

from .api import ApiConnector
from .search import SearchConnector
from .board import BoardConnector


class ConnectorFactory:
    """Creates the appropriate connector from a source configuration."""

    CONNECTOR_TYPES = {
        'api': ApiConnector,
        'api_or_search': ApiConnector,
        'search': SearchConnector,
        'board': BoardConnector,
    }

    @classmethod
    def create(cls, source_config: dict):
        source_type = source_config.get('type')
        connector_class = cls.CONNECTOR_TYPES.get(source_type)

        if connector_class is None:
            raise ValueError(f'Unsupported connector type: {source_type}')

        return connector_class(source_config)


class SourceRegistry:
    """Loads and provides access to the configured job sources."""

    def __init__(self, path='config/job_sources.json'):
        self.path = Path(path)
        self.sources = self._load()

    def _load(self):
        data = json.loads(self.path.read_text(encoding='utf-8'))
        return data.get('sources', [])

    def enabled_sources(self):
        return [source for source in self.sources if source.get('enabled', False)]

    def connectors(self):
        return [ConnectorFactory.create(source) for source in self.enabled_sources()]
