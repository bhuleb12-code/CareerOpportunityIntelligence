import json
from pathlib import Path

from src.collectors import collection_pipeline
from src.analysis.job_normalizer import normalize_job, save_json
from src.analysis.job_requirement_extractor import extract_requirements
from src.analysis.job_fit import (
    load_equivalencies,
    load_json as load_fit_json,
    generate_fit_report
)
from src.analysis.job_ranker import (
    load_reports,
    rank_reports,
    save_ranked_jobs,
    print_ranked_jobs
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]

COLLECTED_JOBS_PATH = (
    PROJECT_ROOT
    / "data"
 / "collected_jobs.json"
)

NORMALIZED_JOBS_DIR = (
    PROJECT_ROOT
    / "data"
    / "normalized_jobs"
)

FIT_REPORTS_DIR = (
    PROJECT_ROOT
    / "data"
    / "fit_reports"
)

RANKED_JOBS_PATH = (
    PROJECT_ROOT
    / "data"
    / "ranked_jobs.json"
)

PROFILE_PATH = (
    PROJECT_ROOT
    / "config"
    / "career_profile.json"
)


def load_json(file_path):
    """Load JSON data from a file."""

    with open(
        file_path,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


def collect_jobs():
    """Run the existing collection pipeline."""

    print()
    print("STEP 1 - JOB COLLECTION")
    print("=" * 40)

    collection_pipeline.main()

    data = load_json(
        COLLECTED_JOBS_PATH
    )

    jobs = data.get(
        "jobs",
        []
    )

    print()
    print(
        "Jobs available for processing:",
        len(jobs)
    )

    return jobs


def normalize_jobs(jobs):
    """Normalize and extract requirements from all collected jobs."""

    print()
    print("STEP 2 - JOB NORMALIZATION")
    print("=" * 40)

    NORMALIZED_JOBS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    normalized_paths = []

    for job in jobs:

        # Step 1: Normalize the raw job
        normalized_job = normalize_job(
            job
        )

        # Step 2: Extract requirements from
        # the job description
        normalized_job = extract_requirements(
            normalized_job
        )

        job_id = normalized_job.get(
            "job_id",
            ""
        )

        safe_job_id = (
            str(job_id)
            .replace("/", "_")
            .replace("\\", "_")
        )

        output_path = (
            NORMALIZED_JOBS_DIR
            / f"{safe_job_id}_normalized.json"
        )

        save_json(
            normalized_job,
            output_path
        )

        normalized_paths.append(
            output_path
        )

        print(
            f"Normalized: "
            f"{normalized_job['position']['title']} "
            f"-> {output_path.name}"
        )

        print(
            f"  Technical skills: "
            f"{len(normalized_job['requirements']['technical_skills'])}"
        )

        print(
            f"  Business skills: "
            f"{len(normalized_job['requirements']['business_skills'])}"
        )

        print(
            f"  Experience: "
            f"{len(normalized_job['requirements']['experience'])}"
        )

        print(
            f"  Languages: "
            f"{len(normalized_job['requirements']['languages'])}"
        )

    print()
    print(
        "Normalized jobs:",
        len(normalized_paths)
    )

    return normalized_paths


def generate_fit_reports(
    normalized_paths,
    profile,
    equivalencies
):
    """Generate fit reports for all normalized jobs."""

    print()
    print("STEP 3 - JOB FIT ANALYSIS")
    print("=" * 40)

    FIT_REPORTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    report_paths = []

    for job_path in normalized_paths:

        print()
        print(
            "Analyzing:",
            job_path.name
        )

        job = load_fit_json(
            job_path
        )

        report = generate_fit_report(
            profile,
            job,
            equivalencies
        )

        report_path = (
            FIT_REPORTS_DIR
            / f"{job_path.stem}_fit_report.json"
        )

        save_json(
            report,
            report_path
        )

        report_paths.append(
            report_path
        )

        print(
            "  Job:",
            report["job_title"]
        )

        print(
            "  Fit Score:",
            report["fit_score"]
        )

        print(
            "  Recommendation:",
            report["recommendation"]
        )

    print()
    print(
        "Fit reports generated:",
        len(report_paths)
    )

    return report_paths


def rank_jobs(report_paths):
    """Rank all generated fit reports."""

    print()
    print("STEP 4 - JOB RANKING")
    print("=" * 40)

    reports = load_reports(
        report_paths
    )

    ranked_jobs = rank_reports(
        reports
    )

    save_ranked_jobs(
        ranked_jobs,
        RANKED_JOBS_PATH
    )

    print_ranked_jobs(
        ranked_jobs
    )

    print()
    print(
        "Ranked jobs saved to:"
    )

    print(
        RANKED_JOBS_PATH
    )

    return ranked_jobs


def main():
    """Run the complete JobHunter AI workflow."""

    print()
    print(
        "JobHunter AI - End-to-End Pipeline"
    )
    print("=" * 40)

    print()
    print(
        "Loading candidate profile..."
    )

    profile = load_json(
        PROFILE_PATH
    )

    equivalencies = (
        load_equivalencies()
    )

    jobs = collect_jobs()

    if not jobs:
        print()
        print(
            "ERROR: No jobs were collected."
        )

        return 1

    normalized_paths = normalize_jobs(
        jobs
    )

    report_paths = generate_fit_reports(
        normalized_paths,
        profile,
        equivalencies
    )

    ranked_jobs = rank_jobs(
        report_paths
    )

    print()
    print(
        "PIPELINE COMPLETE"
    )
    print("=" * 40)

    print(
        "Jobs collected:",
        len(jobs)
    )

    print(
        "Jobs normalized:",
        len(normalized_paths)
    )

    print(
        "Fit reports:",
        len(report_paths)
    )

    print(
        "Jobs ranked:",
        len(ranked_jobs)
    )

    return 0


if __name__ == "__main__":
    raise SystemExit(
        main()
    )