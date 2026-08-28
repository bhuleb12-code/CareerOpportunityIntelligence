from models.search import SearchRequest
from models.search_result import SearchResult
from connectors.search_coordinator import SearchCoordinator


class SearchService:
    """Application-level interface for multi-source job discovery."""

    def __init__(self):
        self.coordinator = SearchCoordinator()

    def search(self, request: SearchRequest) -> SearchResult:
        """Return jobs and search destinations for the request."""
        destinations = self.coordinator.build_search_destinations(request)

        return SearchResult(
            jobs=[],
            destinations=destinations,
        )