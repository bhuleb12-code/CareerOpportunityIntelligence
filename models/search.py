from dataclasses import dataclass


@dataclass
class SearchRequest:
    keywords: str
    location: str
    country: str
    remote: bool = False
    limit: int = 20
