import json
from pathlib import Path

from src.analysis.job_normalizer import normalize_job
from src.analysis.job_fit import (
    load_equivalencies,
    generate_fit_report
)
from src.analysis.job_ranker import rank_reports


PROJECT_ROOT = Path(__file__).resolve().parents[1]

PROFILE_PATH = (
    PROJECT_ROOT
    / "config"
    / "career_profile.json"
)

EQUIVALENCIES_PATH = (
    PROJECT_ROOT
    / "config"
    / "skill_equivalencies.json"
)

RAW_JOB_PATH = (
    PROJECT_ROOT
    / "data"
    / "test_raw_job.json"
)


def load_json(file_path):
    """Load JSON data from a file."""

    with open(
        file_path,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


def test_job_processing_pipeline():
    """
    Verify that a raw job can move through the
    normalization, fit analysis, and ranking stages.
    """

    profile = load_json(
        PROFILE_PATH
    )

    equivalencies = load_json(
        EQUIVALENCIES_PATH
    )

    raw_job = load_json(
        RAW_JOB_PATH
    )

    normalized_job = normalize_job(
        raw_job
    )

    assert normalized_job["job_id"] == raw_job["job_id"]

    assert (
        normalized_job["position"]["title"]
        == raw_job["position"]["title"]
    )

    assert (
        normalized_job["employer"]["name"]
        == raw_job["employer"]["name"]
    )

    report = generate_fit_report(
        profile,
        normalized_job,
        equivalencies
    )

    assert "fit_score" in report
    assert "recommendation" in report
    assert "job_title" in report
    assert "employer" in report

    assert isinstance(
        report["fit_score"],
        (int, float)
    )

    assert 0 <= report["fit_score"] <= 100

    ranked_jobs = rank_reports(
        [report]
    )

    assert len(ranked_jobs) == 1

    assert ranked_jobs[0]["rank"] == 1

    assert (
        ranked_jobs[0]["job_title"]
        == normalized_job["position"]["title"]
    )


def test_multiple_jobs_can_be_ranked():
    """
    Verify that multiple fit reports can be ranked
    independently.
    """

    profile = load_json(
        PROFILE_PATH
    )

    equivalencies = load_json(
        EQUIVALENCIES_PATH
    )

    raw_job = load_json(
        RAW_JOB_PATH
    )

    normalized_job = normalize_job(
        raw_job
    )

    report_one = generate_fit_report(
        profile,
        normalized_job,
        equivalencies
    )

    second_job = json.loads(
        json.dumps(normalized_job)
    )

    second_job["job_id"] = "TEST-SECOND-JOB"
    second_job["position"]["title"] = (
        "Systems Analyst"
    )

    report_two = generate_fit_report(
        profile,
        second_job,
        equivalencies
    )

    ranked_jobs = rank_reports(
        [
            report_one,
            report_two
        ]
    )

    assert len(ranked_jobs) == 2

    assert ranked_jobs[0]["rank"] == 1
    assert ranked_jobs[1]["rank"] == 2

    assert (
        ranked_jobs[0]["fit_score"]
        >= ranked_jobs[1]["fit_score"]
    )