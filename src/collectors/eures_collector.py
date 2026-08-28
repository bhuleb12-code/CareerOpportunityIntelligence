import requests

from .base_collector import BaseJobCollector


class EURESJobCollector(BaseJobCollector):
    """
    Collector for real job vacancies exposed by
    the EURES public search API.
    """

    API_URL = (
        "https://europa.eu/eures/api/"
        "jv-searchengine/public/jv-search/search"
    )

    COUNTRY_CODES = {
        "Germany": "DE",
        "Netherlands": "NL",
        "Norway": "NO",
        "Sweden": "SE",
        "Denmark": "DK",
        "Switzerland": "CH",
    }

    def __init__(self, source_name="EURES"):
        self.source_name = source_name

    @property
    def name(self):
        return self.source_name

    def build_payload(self, search_params):
        """
        Build the EURES search request.
        """

        role = search_params.get(
            "role",
            "Business Analyst"
        )

        payload = {
            "resultsPerPage": search_params.get(
                "limit",
                20
            ),

            "page": 1,

            "sortSearch": "BEST_MATCH",

            "keywords": [
                {
                    "keyword": role,
                    "specificSearchCode": "EVERYWHERE"
                }
            ],

            "publicationPeriod": None,
            "occupationUris": [],
            "skillUris": [],
            "requiredExperienceCodes": [],
            "positionScheduleCodes": [],
            "sectorCodes": [],
            "educationAndQualificationLevelCodes": [],
            "positionOfferingCodes": [],
            "locationCodes": [],
            "euresFlagCodes": [],
            "otherBenefitsCodes": [],
            "requiredLanguages": [],
            "minNumberPost": None,

            "sessionId": "jobhunter-ai-eures",

            "requestLanguage": "en"
        }

        return payload

    def fetch_jobs(self, search_params):
        """
        Send the search request to EURES.
        """

        payload = self.build_payload(
            search_params
        )

        headers = {
            "User-Agent": (
                "Mozilla/5.0 "
                "(Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 "
                "(KHTML, like Gecko) "
                "Chrome/151.0 Safari/537.36"
            ),

            "Accept": "application/json",

            "Content-Type": "application/json"
        }

        response = requests.post(
            self.API_URL,
            json=payload,
            headers=headers,
            timeout=30
        )

        response.raise_for_status()

        return response.json()

    def get_country_code(self, country):
        """
        Convert a country name to an EURES country code.
        """

        if not country:
            return ""

        return self.COUNTRY_CODES.get(
            country,
            country.upper()
        )

    def job_matches_country(self, raw_job, requested_country):
        """
        Determine whether an EURES vacancy belongs to
        the requested country.
        """

        if not requested_country:
            return True

        requested_code = self.get_country_code(
            requested_country
        )

        location_map = raw_job.get(
            "locationMap"
        ) or {}

        if not location_map:
            return False

        available_countries = {
            str(country).upper()
            for country in location_map.keys()
        }

        return requested_code.upper() in available_countries

    def normalize_job(self, raw_job):
        """
        Convert an EURES vacancy into the common
        JobHunter-AI raw-job structure.
        """

        title = (
            raw_job.get("title")
            or "Untitled position"
        )

        employer = raw_job.get(
            "employer"
        ) or {}

        employer_name = (
            employer.get("name")
            or "Unknown employer"
        )

        location_map = raw_job.get(
            "locationMap"
        ) or {}

        countries = list(
            location_map.keys()
        )

        country = (
            countries[0]
            if countries
            else ""
        )

        job_id = raw_job.get(
            "id",
            ""
        )

        description = (
            raw_job.get("description")
            or ""
        )

        application_url = (
            raw_job.get("webPage")
            or raw_job.get("url")
            or ""
        )

        job = {
            "job_id": job_id,

            "source": {
                "name": self.source_name,
                "type": "api",
                "url": self.API_URL
            },

            "employer": {
                "name": employer_name
            },

            "position": {
                "title": title,

                "employment_type": "",

                "contract_type": "",

                "seniority": "",

                "department": ""
            },

            "location": {
                "city": "",

                "region": "",

                "country": country,

                "remote": False,

                "hybrid": False,

                "relocation_support": False
            },

            "language_requirements": raw_job.get(
                "availableLanguages",
                []
            ),

            "salary": {},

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

            "description": description,

            "application": {
                "url": application_url,

                "deadline": "",

                "application_method": "Online"
            }
        }

        return job

    def search(self, search_params):
        """
        Search EURES and return normalized jobs
        matching the requested country.
        """

        requested_country = search_params.get(
            "country",
            ""
        )

        limit = search_params.get(
            "limit",
            20
        )

        data = self.fetch_jobs(
            search_params
        )

        raw_jobs = data.get(
            "jvs",
            []
        )

        jobs = []

        for raw_job in raw_jobs:

            if not self.job_matches_country(
                raw_job,
                requested_country
            ):
                continue

            job = self.normalize_job(
                raw_job
            )

            if self.validate_result(job):

                jobs.append(job)

            if len(jobs) >= limit:
                break

        return jobs


if __name__ == "__main__":

    collector = EURESJobCollector()

    jobs = collector.search(
        {
            "role": "Business Analyst",
            "country": "Germany",
            "limit": 5
        }
    )

    print(
        "EURES jobs returned:",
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