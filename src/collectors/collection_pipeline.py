import json
from pathlib import Path
from datetime import datetime, timezone

from src.collectors.collector_manager import CollectorManager
from src.collectors.mock_collector import MockJobCollector
from src.collectors.search_config import (
    load_profile,
    build_search_config
)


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


def build_collection_parameters(profile):
    """
    Build the search parameters used by the current
    collector interface.

    The profile may contain multiple target roles and
    locations. For the current mock collection stage,
    the first configured role and location are used.
    """

    search_config = build_search_config(
        profile
    )

    roles = search_config.get(
        "roles",
        []
    )

    locations = search_config.get(
        "locations",
        []
    )

    if not roles:
        raise ValueError(
            "No target roles found in career profile."
        )

    if not locations:
        raise ValueError(
            "No target locations found in career profile."
        )

    return {
        "role": roles[0],
        "country": locations[0]
    }


def main():

    print(
        "JobHunter AI - Collection Pipeline"
    )
    print("=" * 40)

    profile = load_profile()

    search_parameters = build_collection_parameters(
        profile
    )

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