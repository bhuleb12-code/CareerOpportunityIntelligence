import requests
from pathlib import Path
from urllib.parse import quote

from src.collectors.base_collector import BaseJobCollector


class WebDiscoveryCollector(BaseJobCollector):
    """
    Public web job-search collector.

    Prototype implementation for discovering jobs from
    publicly accessible job-search result pages.
    """

    def __init__(
        self,
        source_name="Federal Employment Agency Jobsuche"
    ):
        self.source_name = source_name

    @property
    def name(self):
        return self.source_name

    def build_search_url(self, search_params):
        """
        Build a public Jobsuche search URL.
        """

        role = search_params.get(
            "role",
            "Business Analyst"
        )

        country = search_params.get(
            "country",
            "Germany"
        )

        query = quote(role)

        url = (
            "https://www.arbeitsagentur.de/jobsuche/"
            f"suche?angebotsart=1"
            f"&suchbereich=jobs"
            f"&was={query}"
        )

        if country:
            url += (
                f"&wo={quote(country)}"
            )

        return url

    def fetch_search_page(self, search_params):
        """
        Retrieve the public search page.
        """

        url = self.build_search_url(
            search_params
        )

        headers = {
            "User-Agent": (
                "Mozilla/5.0 "
                "(Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 "
                "(KHTML, like Gecko) "
                "Chrome/151.0 Safari/537.36"
            )
        }

        response = requests.get(
            url,
            headers=headers,
            timeout=20
        )

        response.raise_for_status()

        return response

    def search(self, search_params):
        """
        Retrieve the public job-search page.

        The response is temporarily saved so that the
        actual website structure can be inspected before
        implementing the job parser.
        """

        response = self.fetch_search_page(
            search_params
        )

        debug_path = (
            Path(__file__).resolve().parents[2]
            / "data"
            / "jobsuche_debug.html"
        )

        debug_path.write_text(
            response.text,
            encoding="utf-8"
        )

        print()
        print(
            "Web discovery source:"
        )
        print(
            self.source_name
        )

        print(
            "HTTP status:",
            response.status_code
        )

        print(
            "Response size:",
            len(response.text),
            "characters"
        )

        print(
            "Debug response saved to:"
        )

        print(
            debug_path
        )

        return []

    def validate_result(self, job):
        """
        Validate a discovered job and require an
        application or source URL.
        """

        if not super().validate_result(job):
            return False

        application_url = (
            job.get("application", {})
            .get("url")
        )

        source_url = (
            job.get("source", {})
            .get("url")
        )

        return bool(
            application_url
            or source_url
        )