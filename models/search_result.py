from dataclasses import dataclass, field
from typing import List

from models.job import Job
from models.destination import SearchDestination


@dataclass
class SearchResult:
    """Unified result returned by the job search application."""

    jobs: List[Job] = field(default_factory=list)
    destinations: List[SearchDestination] = field(default_factory=list)
