import re
from html import unescape

import requests

from .base_collector import BaseJobCollector


class CanadaJobBankCollector(BaseJobCollector):
    """
    Collector for live jobs from Canada's Job Bank.

    This collector intentionally keeps the Canada-specific
    scraping logic isolated from the rest of JobHunter AI.
    """

    BASE_URL = "https://www.jobbank.gc.ca"

    SEARCH_URL = (
        "https://www.jobbank.gc.ca/jobsearch/"
        "jobsearch"
    )

    def __init__(self, source_name="Canada Job Bank"):
        self.source_name = source_name

    @property
    def name(self):
        return self.source_name

    def clean(self, value):
        """Clean extracted HTML text."""

        value = unescape(value)
        value = re.sub(r"\s+", " ", value)

        return value.strip()

    def fetch_page(self, role):
        """Fetch a live Job Bank search page."""

        params = {
            "searchstring": role
        }

        headers = {
            "User-Agent": (
                "Mozilla/5.0 "
                "(Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 "
                "(KHTML, like Gecko) "
                "Chrome/151.0 Safari/537.36"
            ),

            "Accept": "text/html,application/xhtml+xml,"
                      "application/xml;q=0.9,*/*;q=0.8"
        }

        response = requests.get(
            self.SEARCH_URL,
            params=params,
            headers=headers,
            timeout=30
        )

        response.raise_for_status()

        return response.text

    def extract_jobs(self, html, role):
        """
        Extract basic job records from Job Bank HTML.
        """

        pattern = re.compile(
            r'<article id="article-(\d+)"[^>]*>'
            r'.*?<a href="([^"]+)"[^>]*'
            r'class="resultJobItem"'
            r'.*?<span class="noctitle">'
            r'\s*(.*?)\s*</span>'
            r'.*?<li class="date">(.*?)</li>'
            r'.*?<li class="business">(.*?)</li>'
            r'.*?<li class="location">'
            r'.*?</li>'
            r'.*?<li class="salary">(.*?)</li>'
            r'.*?<li class="source">'
            r'.*?Job number:.*?</span>.*?'
            r'(\d+)\s*</li>',
            re.I | re.S
        )

        matches = pattern.findall(html)

        jobs = []

        for match in matches:

            job_id = match[0]

            title = self.clean(
                match[2]
            )

            date_posted = self.clean(
                match[3]
            )

            employer = self.clean(
                match[4]
            )

            salary = self.clean(
                match[5]
            )

            job_number = match[6]

            url = (
                f"{self.BASE_URL}"
                f"/jobsearch/jobposting/{job_id}"
            )

            jobs.append(
                {
                    "job_id": job_id,
                    "title": title,
                    "employer": employer,
                    "date_posted": date_posted,
                    "salary": salary,
                    "job_number": job_number,
                    "url": url,
                    "search_term": role
                }
            )

        return jobs

    def normalize_job(self, raw_job):
        """
        Convert a Job Bank record into the common
        JobHunter AI job structure.
        """

        return {
            "job_id": raw_job["job_id"],

            "source": {
                "name": self.source_name,
                "type": "web",
                "url": self.SEARCH_URL
            },

            "employer": {
                "name": raw_job["employer"]
            },

            "position": {
                "title": raw_job["title"],
                "employment_type": "",
                "contract_type": "",
                "seniority": "",
                "department": ""
            },

            "location": {
                "city": "",
                "region": "",
                "country": "Canada",
                "remote": False,
                "hybrid": False,
                "relocation_support": False
            },

            "language_requirements": [],

            "salary": {
                "display": raw_job["salary"]
            },

            "requirements": {
                "education": [],
                "experience": [],
                "technical_skills": [],
                "business_skills": [],
                "industry_experience": [],
                "certifications": [],
                "languages": []
            },

            "responsibilities": [],

            "benefits": [],

            "description": "",

            "application": {
                "url": raw_job["url"],
                "deadline": "",
                "application_method": "Online"
            },

            "metadata": {
                "date_posted": raw_job["date_posted"],
                "job_number": raw_job["job_number"],
                "search_term": raw_job["search_term"]
            }
        }

    def search(self, search_params):
        """
        Search Canada's Job Bank and return normalized jobs.
        """

        role = search_params.get(
            "role",
            "Business Analyst"
        )

        limit = search_params.get(
            "limit",
            20
        )

        html = self.fetch_page(
            role
        )

        raw_jobs = self.extract_jobs(
            html,
            role
        )

        jobs = []

        seen = set()

        for raw_job in raw_jobs:

            job_id = raw_job["job_id"]

            if job_id in seen:
                continue

            seen.add(job_id)

            job = self.normalize_job(
                raw_job
            )

            if self.validate_result(job):

                jobs.append(job)

            if len(jobs) >= limit:
                break

        return jobs


if __name__ == "__main__":

    collector = CanadaJobBankCollector()

    jobs = collector.search(
        {
            "role": "Business Analyst",
            "limit": 5
        }
    )

    print(
        "Canada Job Bank jobs returned:",
        len(jobs)
    )

    for job in jobs:

        print(
            job["position"]["title"],
            "->",
            job["employer"]["name"],
            "->",
            job["location"]["country"]
        )