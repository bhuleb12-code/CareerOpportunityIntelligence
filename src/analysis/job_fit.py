
import argparse
import json
import re
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

PROFILE_PATH = PROJECT_ROOT / "config" / "career_profile.json"
JOB_PATH = PROJECT_ROOT / "data" / "normalized_test_job.json"
EQUIVALENCY_PATH = PROJECT_ROOT / "config" / "skill_equivalencies.json"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "data" / "fit_reports"


WEIGHTS = {
    "technical_skills": 0.30,
    "business_skills": 0.20,
    "experience": 0.20,
    "education": 0.10,
    "language": 0.20
}


def load_json(file_path):
    """Load a JSON file."""

    with open(
        file_path,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


def normalize_text(value):
    """Normalize text for comparison."""

    value = str(value).lower()
    value = value.replace("&", "and")
    value = re.sub(
        r"[^a-z0-9+#.\- ]+",
        " ",
        value
    )
    value = re.sub(
        r"\s+",
        " ",
        value
    )

    return value.strip()


def load_equivalencies():
    """Load skill equivalency configuration."""

    data = load_json(
        EQUIVALENCY_PATH
    )

    equivalencies = {}

    for canonical, alternatives in data.get(
        "equivalencies",
        {}
    ).items():

        canonical_normalized = normalize_text(
            canonical
        )

        equivalencies[canonical_normalized] = {
            normalize_text(canonical),
            *[
                normalize_text(item)
                for item in alternatives
            ]
        }

    return equivalencies


def build_candidate_skill_set(profile):
    """Build searchable candidate skills."""

    skills = set()

    technical_skills = profile.get(
        "technical_skills",
        {}
    )

    for category_values in technical_skills.values():

        for skill in category_values:

            skills.add(
                normalize_text(skill)
            )

    for skill in profile.get(
        "business_skills",
        []
    ):

        skills.add(
            normalize_text(skill)
        )

    for skill in profile.get(
        "domain_experience",
        []
    ):

        skills.add(
            normalize_text(skill)
        )

    return skills


def build_candidate_evidence(profile):
    """Build candidate evidence index."""

    evidence = {}

    for skill, details in profile.get(
        "skill_evidence",
        {}
    ).items():

        evidence[
            normalize_text(skill)
        ] = details

    return evidence


def find_equivalent_skill(
    requirement,
    candidate_skills,
    equivalencies
):
    """
    Determine whether a candidate skill is equivalent
    or closely related to a job requirement.
    """

    requirement_normalized = normalize_text(
        requirement
    )

    if requirement_normalized in candidate_skills:

        return {
            "type": "direct",
            "candidate_skill": requirement
        }

    for canonical, alternatives in equivalencies.items():

        if requirement_normalized not in alternatives:
            continue

        for candidate_skill in candidate_skills:

            if candidate_skill in alternatives:

                if candidate_skill == requirement_normalized:
                    continue

                return {
                    "type": "equivalent",
                    "candidate_skill": candidate_skill,
                    "canonical_skill": canonical
                }

    return None


def match_items(
    required_items,
    candidate_skills,
    equivalencies
):
    """
    Compare job requirements with candidate skills.

    Returns:
        direct_matches
        equivalent_matches
        transferable
        missing
    """

    direct_matches = []
    equivalent_matches = []
    transferable = []
    missing = []

    for requirement in required_items:

        result = find_equivalent_skill(
            requirement,
            candidate_skills,
            equivalencies
        )

        if result:

            if result["type"] == "direct":

                direct_matches.append(
                    requirement
                )

            elif result["type"] == "equivalent":

                equivalent_matches.append({
                    "job_requirement": requirement,
                    "candidate_skill": result[
                        "candidate_skill"
                    ],
                    "canonical_skill": result[
                        "canonical_skill"
                    ]
                })

            continue

        requirement_normalized = normalize_text(
            requirement
        )

        partial_match = False

        for candidate_skill in candidate_skills:

            if (
                requirement_normalized in candidate_skill
                or candidate_skill in requirement_normalized
            ):

                transferable.append({
                    "job_requirement": requirement,
                    "candidate_skill": candidate_skill
                })

                partial_match = True
                break

        if not partial_match:

            missing.append(
                requirement
            )

    return (
        direct_matches,
        equivalent_matches,
        transferable,
        missing
    )


def calculate_percentage(
    direct_matches,
    equivalent_matches,
    transferable,
    missing
):
    """Calculate category score."""

    total = (
        len(direct_matches)
        + len(equivalent_matches)
        + len(transferable)
        + len(missing)
    )

    if total == 0:
        return 100.0

    score = (
        len(direct_matches)
        + (len(equivalent_matches) * 0.90)
        + (len(transferable) * 0.60)
    ) / total

    return round(
        score * 100,
        2
    )


def score_skill_category(
    requirements,
    candidate_skills,
    equivalencies
):
    """Score a skill category."""

    (
        direct_matches,
        equivalent_matches,
        transferable,
        missing
    ) = match_items(
        requirements,
        candidate_skills,
        equivalencies
    )

    return {
        "score": calculate_percentage(
            direct_matches,
            equivalent_matches,
            transferable,
            missing
        ),
        "direct_matches": direct_matches,
        "equivalent_matches": equivalent_matches,
        "transferable": transferable,
        "missing": missing
    }


def score_technical_skills(
    job,
    candidate_skills,
    equivalencies
):
    """Score technical skills."""

    requirements = job[
        "requirements"
    ].get(
        "technical_skills",
        []
    )

    return score_skill_category(
        requirements,
        candidate_skills,
        equivalencies
    )


def score_business_skills(
    job,
    candidate_skills,
    equivalencies
):
    """Score business skills."""

    requirements = job[
        "requirements"
    ].get(
        "business_skills",
        []
    )

    return score_skill_category(
        requirements,
        candidate_skills,
        equivalencies
    )


def score_experience(
    job,
    profile
):
    """Compare experience and industry requirements."""

    required_experience = job[
        "requirements"
    ].get(
        "experience",
        []
    )

    required_industries = job[
        "requirements"
    ].get(
        "industry_experience",
        []
    )

    candidate_domains = {
        normalize_text(item)
        for item in profile.get(
            "domain_experience",
            []
        )
    }

    matched_industries = []
    missing_industries = []

    for industry in required_industries:

        normalized = normalize_text(
            industry
        )

        if normalized in candidate_domains:

            matched_industries.append(
                industry
            )

        else:

            missing_industries.append(
                industry
            )

    experience_score = 100.0

    if required_experience:

        summary = profile.get(
            "candidate",
            {}
        ).get(
            "career_summary",
            ""
        )

        if "10+" in summary:

            experience_score = 100.0

        else:

            experience_score = 70.0

    if required_industries:

        industry_score = (
            len(matched_industries)
            / len(required_industries)
        ) * 100

    else:

        industry_score = 100.0

    final_score = (
        experience_score * 0.60
        + industry_score * 0.40
    )

    return {
        "score": round(
            final_score,
            2
        ),
        "required_experience": required_experience,
        "matched_industries": matched_industries,
        "missing_industries": missing_industries
    }


def score_education(
    job,
    profile
):
    """Perform basic education compatibility assessment."""

    requirements = job[
        "requirements"
    ].get(
        "education",
        []
    )

    if not requirements:

        return {
            "score": 100.0,
            "status": "not_required"
        }

    education = profile.get(
        "education",
        []
    )

    if education:

        return {
            "score": 100.0,
            "status": "candidate_has_formal_education"
        }

    return {
        "score": 0.0,
        "status": "education_not_found"
    }


def score_languages(
    job,
    profile
):
    """Compare required languages."""

    required_languages = job.get(
        "language_requirements",
        []
    )

    candidate_languages = {
        normalize_text(language)
        for language in profile.get(
            "languages",
            {}
        ).keys()
    }

    if not required_languages:

        return {
            "score": 100.0,
            "matched": [],
            "missing": []
        }

    matched = []
    missing = []

    for language in required_languages:

        normalized = normalize_text(
            language
        )

        if normalized in candidate_languages:

            matched.append(
                language
            )

        else:

            missing.append(
                language
            )

    score = (
        len(matched)
        / len(required_languages)
    ) * 100

    return {
        "score": round(
            score,
            2
        ),
        "matched": matched,
        "missing": missing
    }


def calculate_overall_score(
    category_scores
):
    """Calculate weighted overall score."""

    total = 0.0

    for category, weight in WEIGHTS.items():

        total += (
            category_scores[
                category
            ]["score"]
            * weight
        )

    return round(
        total,
        2
    )


def determine_recommendation(
    score
):
    """Convert score into recommendation."""

    if score >= 85:
        return "STRONG MATCH"

    if score >= 70:
        return "REVIEW"

    if score >= 55:
        return "WEAK MATCH"

    return "LOW MATCH"


def generate_fit_report(
    profile,
    job,
    equivalencies
):
    """Generate complete job-fit report."""

    candidate_skills = (
        build_candidate_skill_set(
            profile
        )
    )

    technical = score_technical_skills(
        job,
        candidate_skills,
        equivalencies
    )

    business = score_business_skills(
        job,
        candidate_skills,
        equivalencies
    )

    experience = score_experience(
        job,
        profile
    )

    education = score_education(
        job,
        profile
    )

    language = score_languages(
        job,
        profile
    )

    category_scores = {
        "technical_skills": technical,
        "business_skills": business,
        "experience": experience,
        "education": education,
        "language": language
    }

    overall_score = calculate_overall_score(
        category_scores
    )

    matched_skills = (
        technical["direct_matches"]
        + [
            item["job_requirement"]
            for item in technical[
                "equivalent_matches"
            ]
        ]
        + business["direct_matches"]
        + [
            item["job_requirement"]
            for item in business[
                "equivalent_matches"
            ]
        ]
    )

    transferable_skills = (
        technical["transferable"]
        + business["transferable"]
    )

    missing_skills = (
        technical["missing"]
        + business["missing"]
    )

    potential_risks = []

    if language["missing"]:

        potential_risks.append(
            "One or more required languages are not confirmed."
        )

    if experience["missing_industries"]:

        potential_risks.append(
            "Required industry experience is not confirmed."
        )

    return {
        "job_id": job["job_id"],
        "job_title": job[
            "position"
        ]["title"],
        "employer": job[
            "employer"
        ]["name"],
        "fit_score": overall_score,
        "recommendation": determine_recommendation(
            overall_score
        ),
        "category_scores": category_scores,
        "matched_skills": matched_skills,
        "transferable_skills": transferable_skills,
        "missing_skills": missing_skills,
        "potential_risks": potential_risks
    }


def save_json(
    data,
    file_path
):
    """Save JSON output."""

    with open(
        file_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            data,
            file,
            indent=2,
            ensure_ascii=False
        )


def resolve_job_paths(
    input_path
):
    """Resolve a single normalized job or a directory of jobs."""

    if input_path.is_dir():

        job_paths = sorted(
            input_path.glob("*.json")
        )

    elif input_path.is_file():

        job_paths = [
            input_path
        ]

    else:

        raise FileNotFoundError(
            f"Job path not found: {input_path}"
        )

    if not job_paths:

        raise FileNotFoundError(
            f"No JSON job files found in: {input_path}"
        )

    return job_paths


def build_output_path(
    job_path,
    output_path,
    batch_mode
):
    """Determine output path for a job-fit report."""

    if batch_mode:

        output_path.mkdir(
            parents=True,
            exist_ok=True
        )

        return (
            output_path
            / f"{job_path.stem}_fit_report.json"
        )

    if output_path:

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        return output_path

    return (
        job_path.parent
        / f"{job_path.stem}_fit_report.json"
    )


def process_job(
    job_path,
    profile,
    equivalencies,
    output_path
):
    """Generate and save a fit report for one job."""

    job = load_json(
        job_path
    )

    report = generate_fit_report(
        profile,
        job,
        equivalencies
    )

    save_json(
        report,
        output_path
    )

    return report


def print_report_summary(
    report,
    output_path
):
    """Print a concise fit-report summary."""

    print()
    print(
        f"Job: {report['job_title']}"
    )

    print(
        f"Employer: {report['employer']}"
    )

    print(
        f"FIT SCORE: {report['fit_score']}"
    )

    print(
        f"RECOMMENDATION: "
        f"{report['recommendation']}"
    )

    print(
        "Report:",
        output_path
    )


def main():
    """Run the Job Fit Engine."""

    parser = argparse.ArgumentParser(
        description="JobHunter AI - Job Fit Engine"
    )

    parser.add_argument(
        "job_path",
        nargs="?",
        default=str(JOB_PATH),
        help=(
            "Path to a normalized job JSON file "
            "or directory of normalized jobs"
        )
    )

    parser.add_argument(
        "--output",
        default=None,
        help=(
            "Output report path for single-job mode "
            "or output directory for batch mode"
        )
    )

    args = parser.parse_args()

    input_path = Path(
        args.job_path
    )

    if not input_path.is_absolute():

        input_path = (
            PROJECT_ROOT
            / input_path
        )

    try:

        job_paths = resolve_job_paths(
            input_path
        )

    except FileNotFoundError as error:

        print()
        print(
            "ERROR:",
            error
        )

        return 1

    batch_mode = input_path.is_dir()

    if args.output:

        output_path = Path(
            args.output
        )

        if not output_path.is_absolute():

            output_path = (
                PROJECT_ROOT
                / output_path
            )

    else:

        output_path = (
            DEFAULT_OUTPUT_DIR
            if batch_mode
            else None
        )

    print(
        "JobHunter AI - Job Fit Engine"
    )

    print(
        "=" * 40
    )

    print(
        "Jobs:",
        len(job_paths)
    )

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

    print(
        "Candidate:",
        profile[
            "candidate"
        ]["name"]
    )

    print()

    print(
        "Processing jobs..."
    )

    reports = []

    for job_path in job_paths:

        report_output_path = (
            build_output_path(
                job_path,
                output_path,
                batch_mode
            )
        )

        print()
        print(
            "Loading job:",
            job_path.name
        )

        job = load_json(
            job_path
        )

        print(
            "Calculating semantic fit..."
        )

        report = generate_fit_report(
            profile,
            job,
            equivalencies
        )

        save_json(
            report,
            report_output_path
        )

        reports.append(
            report
        )

        print_report_summary(
            report,
            report_output_path
        )

    print()

    print(
        "Fit analysis complete."
    )

    print(
        "Reports generated:",
        len(reports)
    )

    return 0


if __name__ == "__main__":
    raise SystemExit(
        main()
    )

