from typing import List

from models.search import SearchRequest
from models.destination import SearchDestination
from .source_manager import SourceManager
from .direct_search import DirectSearchConnector


class SearchCoordinator:
    """Coordinates multi-source job discovery."""

    def __init__(self):
        self.source_manager = SourceManager()

    def build_search_destinations(self, request: SearchRequest) -> List[SearchDestination]:
        destinations = []

        for source in self.source_manager.relevant_sources(request):
            if source.get('search_mode') == 'direct':
                destination = DirectSearchConnector(source).search(request)
                if destination:
                    destinations.append(destination)

        return destinations
