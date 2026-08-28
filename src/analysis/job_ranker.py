import json
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DEFAULT_REPORT = (
    PROJECT_ROOT
    / "data"
    / "normalized_test_job_fit_report.json"
)

DEFAULT_OUTPUT = (
    PROJECT_ROOT
    / "data"
    / "ranked_jobs.json"
)


def load_json(file_path):
    """Load JSON data from a file."""

    with open(
        file_path,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


def load_reports(file_paths):
    """Load multiple fit reports."""

    reports = []

    for file_path in file_paths:

        report = load_json(file_path)

        reports.append(report)

    return reports


def resolve_report_paths(paths):
    """Resolve individual report files and directories."""

    report_paths = []

    for path in paths:

        if path.is_dir():

            report_paths.extend(
                sorted(path.glob("*.json"))
            )

        elif path.is_file():

            report_paths.append(path)

        else:

            raise FileNotFoundError(
                f"Report path not found: {path}"
            )

    return report_paths


def rank_reports(reports):
    """
    Rank job-fit reports by descending fit score.

    A higher fit score receives a higher ranking.
    """

    ranked = sorted(
        reports,
        key=lambda report: report.get(
            "fit_score",
            0
        ),
        reverse=True
    )

    for position, report in enumerate(
        ranked,
        start=1
    ):

        report["rank"] = position

    return ranked


def save_ranked_jobs(
    ranked_jobs,
    output_path
):
    """Save ranked jobs."""

    output = {
        "ranking_version": "1.0",
        "job_count": len(ranked_jobs),
        "jobs": ranked_jobs
    }

    with open(
        output_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            output,
            file,
            indent=2,
            ensure_ascii=False
        )


def print_ranked_jobs(ranked_jobs):
    """Display ranked jobs."""

    print()
    print(
        "RANKED JOBS"
    )
    print("=" * 40)

    for job in ranked_jobs:

        print()

        print(
            f"#{job['rank']} "
            f"{job['job_title']}"
        )

        print(
            f"    Employer: "
            f"{job['employer']}"
        )

        print(
            f"    Fit Score: "
            f"{job['fit_score']}"
        )

        print(
            f"    Recommendation: "
            f"{job['recommendation']}"
        )


def main():

    print(
        "JobHunter AI - Job Ranking Engine"
    )
    print("=" * 40)

    if len(sys.argv) > 1:

        report_paths = [
            Path(path)
            for path in sys.argv[1:]
        ]

    else:

        report_paths = [
            DEFAULT_REPORT
        ]

    print(
        "Reports:",
        len(report_paths)
    )

    print()
    print(
        "Resolving fit reports..."
    )

    report_paths = resolve_report_paths(
        report_paths
    )

    print(
        "Fit reports found:",
        len(report_paths)
    )

    print()
    print(
        "Loading fit reports..."
    )

    reports = load_reports(
        report_paths
    )

    print(
        "Ranking jobs..."
    )

    ranked_jobs = rank_reports(
        reports
    )

    save_ranked_jobs(
        ranked_jobs,
        DEFAULT_OUTPUT
    )

    print_ranked_jobs(
        ranked_jobs
    )

    print()
    print(
        "Ranking complete."
    )

    print(
        "Output:",
        DEFAULT_OUTPUT
    )


if __name__ == "__main__":
    main()