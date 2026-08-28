from models.job import Job
from .url_builder import SearchUrlBuilder


class JobLinker:
    """Ensures every job has a useful destination for the user."""

    @staticmethod
    def add_search_url(job: Job, source_config: dict) -> Job:
        if not job.search_url:
            job.search_url = SearchUrlBuilder.build(
                source_config,
                job.title,
                job.location,
            )
        return job
