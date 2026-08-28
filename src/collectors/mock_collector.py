
from .base_collector import BaseJobCollector


class MockJobCollector(BaseJobCollector):
    """
    Simulated job collector used for testing the
    multi-source JobHunter AI architecture.
    """

    def __init__(self, source_name="Mock Job Source"):
        self.source_name = source_name

    @property
    def name(self):
        return self.source_name

    def search(self, search_params):
        """
        Simulate a job search.

        Parameters:
            search_params (dict): Search criteria.

        Returns:
            list: Simulated jobs.
        """

        role = search_params.get(
            "role",
            "Business Analyst"
        )

        country = search_params.get(
            "country",
            "Germany"
        )

        source_id = (
            self.source_name
            .upper()
            .replace(" ", "-")
        )

        jobs = [
            {
                "job_id": f"MOCK-{source_id}-001",

                "source": {
                    "name": self.source_name,
                    "type": "mock",
                    "url": (
                        f"https://example.com/jobs/"
                        f"MOCK-{source_id}-001"
                    )
                },

                "employer": {
                    "name": "Example Industrial Systems GmbH",
                    "industry": "Manufacturing"
                },

                "position": {
                    "title": role,
                    "employment_type": "Full-time",
                    "contract_type": "Permanent",
                    "seniority": "Mid-level",
                    "department": "Business Systems"
                },

                "location": {
                    "city": "Munich",
                    "region": "Bavaria",
                    "country": country,
                    "remote": False,
                    "hybrid": True,
                    "relocation_support": True
                },

                "language_requirements": [
                    "English"
                ],

                "salary": {
                    "currency": "EUR",
                    "minimum": 60000,
                    "maximum": 75000,
                    "period": "year"
                },

                "requirements": {
                    "education": [
                        "Bachelor's degree in IT or related field"
                    ],

                    "experience": [
                        "3+ years of business systems experience"
                    ],

                    "technical_skills": [
                        "SQL",
                        "Python",
                        "Power BI"
                    ],

                    "business_skills": [
                        "Business Analysis",
                        "Stakeholder Engagement"
                    ],

                    "industry_experience": [
                        "Manufacturing"
                    ],

                    "certifications": [],

                    "languages": [
                        "English"
                    ]
                },

                "responsibilities": [
                    "Analyse business requirements",
                    "Develop business intelligence reports",
                    "Support digital transformation initiatives"
                ],

                "benefits": [
                    "Hybrid working",
                    "Professional development"
                ],

                "description": (
                    "Business systems analyst supporting "
                    "manufacturing and digital transformation."
                ),

                "application": {
                    "url": (
                        f"https://example.com/apply/"
                        f"MOCK-{source_id}-001"
                    ),
                    "deadline": "",
                    "application_method": "Online"
                }
            }
        ]

        return jobs


if __name__ == "__main__":
    collector = MockJobCollector(
        "German Jobs"
    )

    jobs = collector.search(
        {
            "role": "Business Analyst",
            "country": "Germany"
        }
    )

    for job in jobs:
        print(
            job["job_id"],
            "->",
            job["position"]["title"]
        )
