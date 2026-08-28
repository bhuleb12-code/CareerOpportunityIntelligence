import json
from pathlib import Path
from datetime import datetime, timezone

from src.collectors.collector_manager import CollectorManager
from src.collectors.eures_collector import EURESJobCollector
from src.collectors.search_config import (
    load_profile,
    build_search_config
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]

OUTPUT_PATH = (
    PROJECT_ROOT
    / "data"
    / "collected_jobs.json"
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
    Build search parameters from the candidate career profile.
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
        "country": locations[0],
        "limit": 20
    }


def main():

    print(
        "JobHunter AI - Real Job Collection Pipeline"
    )

    print("=" * 50)

    # Load candidate profile
    profile = load_profile()

    # Build search parameters
    search_parameters = build_collection_parameters(
        profile
    )

    print()
    print(
        "Search parameters:"
    )

    for key, value in search_parameters.items():

        print(
            f"  {key}: {value}"
        )

    # Create collector manager
    manager = CollectorManager()

    # Register REAL EURES collector
    manager.register(
        EURESJobCollector(
            "EURES"
        )
    )

    print()
    print(
        "Collectors:",
        ", ".join(
            manager.list_collectors()
        )
    )

    print()
    print(
        "Collecting real jobs..."
    )

    try:

        jobs = manager.search_all(
            search_parameters
        )

    except Exception as error:

        print()
        print(
            "[ERROR] Job collection failed."
        )

        print(
            type(error).__name__,
            ":",
            error
        )

        return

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

    # Save results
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

    # Display jobs
    print()

    if not valid_jobs:

        print(
            "No valid jobs were returned."
        )

        return

    print(
        "Collected jobs:"
    )

    print(
        "-" * 70
    )

    for number, job in enumerate(
        valid_jobs,
        start=1
    ):

        source = (
            job
            .get("source", {})
            .get("name", "Unknown source")
        )

        title = (
            job
            .get("position", {})
            .get("title", "Untitled position")
        )

        employer = (
            job
            .get("employer", {})
            .get("name", "Unknown employer")
        )

        country = (
            job
            .get("location", {})
            .get("country", "")
        )

        print(
            f"{number}. {title}"
        )

        print(
            f"   Employer: {employer}"
        )

        print(
            f"   Country:  {country}"
        )

        print(
            f"   Source:   {source}"
        )

        print(
            "-" * 70
        )


if __name__ == "__main__":
    main()