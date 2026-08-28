from dataclasses import dataclass


@dataclass
class SearchDestination:
    source: str
    region: str
    search_mode: str
    url: str
