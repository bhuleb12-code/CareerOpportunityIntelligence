from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class Job:
    title: str
    company: str
    location: str
    country: str
    source: str
    job_url: Optional[str] = None
    search_url: Optional[str] = None
    description: str = ''
    requirements: List[str] = field(default_factory=list)
    match_score: Optional[float] = None
    match_reasons: List[str] = field(default_factory=list)
    cover_letter: Optional[str] = None
