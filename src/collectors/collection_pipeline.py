import json
from pathlib import Path
from datetime import datetime, timezone

from src.collectors.collector_manager import CollectorManager
from src.collectors.mock_collector import MockJobCollector


PROJECT_ROOT = Path(__file__).resolve().parents[2]

OUTPUT_PATH = (
    PROJECT_ROOT
    / "data"
    / "collected_test_jobs.json"
)


def save_jobs(jobs, file_path):
    """Save collected jobs to JSON."""

    output = {
        "collection_version": "1.0",
        "collected_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "job_count": len(jobs),
        "jobs": jobs
    }

    with open(
        file_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            output,
            file,
            indent=2,
            ensure_ascii=False
        )


def main():

    print(
        "JobHunter AI - Collection Pipeline"
    )
    print("=" * 40)

    manager = CollectorManager()

    manager.register(
        MockJobCollector(
            "German Jobs"
        )
    )

    manager.register(
        MockJobCollector(
            "International Jobs"
        )
    )

    search_parameters = {
        "role": "Business Analyst",
        "country": "Germany"
    }

    print(
        "Collectors:",
        ", ".join(
            manager.list_collectors()
        )
    )

    print()
    print(
        "Search parameters:"
    )

    for key, value in search_parameters.items():
        print(
            f"  {key}: {value}"
        )

    print()
    print(
        "Collecting jobs..."
    )

    jobs = manager.search_all(
        search_parameters
    )

    valid_jobs = jobs

    print()
    print(
        "Collection complete."
    )

    print(
        "Jobs collected:",
        len(jobs)
    )

    print(
        "Valid jobs:",
        len(valid_jobs)
    )

    save_jobs(
        valid_jobs,
        OUTPUT_PATH
    )

    print()
    print(
        "Output:"
    )

    print(
        OUTPUT_PATH
    )

    print()

    for job in valid_jobs:

        print(
            f"{job['source']['name']} -> "
            f"{job['position']['title']} -> "
            f"{job['employer']['name']}"
        )


if __name__ == "__main__":
    main()