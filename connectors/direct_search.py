from models.search import SearchRequest
from models.destination import SearchDestination
from .url_builder import SearchUrlBuilder


class DirectSearchConnector:
    def __init__(self, source_config):
        self.source_config = source_config


    def search(self, request: SearchRequest) -> SearchDestination:
        url = SearchUrlBuilder.build(
            self.source_config,
            request.keywords,
            request.location,
        )

        return SearchDestination(
            source=self.source_config['name'],
            region=self.source_config['region'],
            search_mode=self.source_config.get('search_mode', 'unknown'),
            url=url,
        )
