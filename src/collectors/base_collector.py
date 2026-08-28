from abc import ABC, abstractmethod


class BaseJobCollector(ABC):
    """
    Base interface for all JobHunter AI job collectors.

    Every collector must:
    1. Have a unique name.
    2. Search for jobs.
    3. Return jobs in a common raw-job structure.
    """

    @property
    @abstractmethod
    def name(self):
        """Return the collector name."""
        pass

    @abstractmethod
    def search(self, search_params):
        """
        Search for jobs.

        Parameters:
            search_params (dict): Search criteria.

        Returns:
            list: Jobs found by the collector.
        """
        pass

    def validate_result(self, job):
        """
        Basic validation for a collected job.

        A collector should provide at least:
        - job title
        - employer
        - source
        """

        if not isinstance(job, dict):
            return False

        if not job.get("position", {}).get("title"):
            return False

        if not job.get("employer", {}).get("name"):
            return False

        if not job.get("source", {}).get("name"):
            return False

        return True