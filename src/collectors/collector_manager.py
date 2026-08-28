from .base_collector import BaseJobCollector


class CollectorManager:
    """
    Coordinates multiple job collectors.

    The manager does not know how an individual source works.
    It only knows that every collector follows BaseJobCollector.
    """

    def __init__(self):
        self.collectors = []

    def register(self, collector):
        """
        Register a job collector.
        """

        if not isinstance(
            collector,
            BaseJobCollector
        ):
            raise TypeError(
                "Collector must inherit from BaseJobCollector."
            )

        self.collectors.append(collector)

    def list_collectors(self):
        """
        Return the names of registered collectors.
        """

        return [
            collector.name
            for collector in self.collectors
        ]

    def search_all(self, search_params):
        """
        Search all registered collectors.

        Returns:
            list: Combined job results.
        """

        all_jobs = []

        for collector in self.collectors:

            jobs = collector.search(
                search_params
            )

            for job in jobs:

                if collector.validate_result(job):
                    all_jobs.append(job)

        return all_jobs