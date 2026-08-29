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
    """Load JSON data from a file."""

    with open(
        file_path,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


def normalize_text(value):
    """Normalize text for comparison."""

    value = str(value).lower()

    value = value.replace(
        "&",
        "and"
    )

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

    if isinstance(
        technical_skills,
        dict
    ):

        for category_values in technical_skills.values():

            if not isinstance(
                category_values,
                list
            ):
                continue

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


def has_valid_partial_match(
    requirement,
    candidate_skill
):
    """
    Determine whether two skills have a legitimate
    partial relationship.

    This deliberately avoids substring matching such as:

        Java -> JavaScript

    because those are different technologies.
    """

    requirement_normalized = normalize_text(
        requirement
    )

    candidate_normalized = normalize_text(
        candidate_skill
    )

    if not requirement_normalized:
        return False

    if not candidate_normalized:
        return False

    requirement_tokens = set(
        requirement_normalized.split()
    )

    candidate_tokens = set(
        candidate_normalized.split()
    )

    if not requirement_tokens:
        return False

    if not candidate_tokens:
        return False

    return requirement_tokens.issubset(
        candidate_tokens
    )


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

        partial_match = False

        for candidate_skill in candidate_skills:

            if has_valid_partial_match(
                requirement,
                candidate_skill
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
        + (
            len(equivalent_matches)
            * 0.90
        )
        + (
            len(transferable)
            * 0.60
        )
    ) / total

    return round(
        score * 100,
        2
    )


def score_skill_category(
    requirements,
    candidate_skills,
    equivalencies,
    priority_config=None
):
    """Score a skill category using requirement priorities."""

    if priority_config is None:

        priority_config = {
            "mandatory": requirements,
            "preferred": [],
            "nice_to_have": []
        }

    direct_matches = []
    equivalent_matches = []
    transferable = []
    missing = []

    priority_weights = {
        "mandatory": 1.0,
        "preferred": 0.75,
        "nice_to_have": 0.50
    }

    weighted_score = 0.0
    weighted_total = 0.0

    for priority_level in (
        "mandatory",
        "preferred",
        "nice_to_have"
    ):

        priority_requirements = priority_config.get(
            priority_level,
            []
        )

        weight = priority_weights[
            priority_level
        ]

        for requirement in priority_requirements:

            weighted_total += weight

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

                    weighted_score += weight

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

                    weighted_score += (
                        weight * 0.90
                    )

                continue

            partial_match = False

            for candidate_skill in candidate_skills:

                if has_valid_partial_match(
                    requirement,
                    candidate_skill
                ):

                    transferable.append({
                        "job_requirement": requirement,
                        "candidate_skill": candidate_skill
                    })

                    weighted_score += (
                        weight * 0.60
                    )

                    partial_match = True

                    break

            if not partial_match:

                missing.append(
                    requirement
                )

    if weighted_total == 0:

        score = 100.0

    else:

        score = (
            weighted_score
            / weighted_total
        ) * 100

    return {
        "score": round(
            score,
            2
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
    equivalencies,
    job.get(
        "requirement_priority",
        {}
    ).get(
        "technical_skills",
        None
    )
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
    equivalencies,
    job.get(
        "requirement_priority",
        {}
    ).get(
        "business_skills",
        None
    )
)


# ---------------------------------------------------------
# EXPERIENCE MATCHING
# ---------------------------------------------------------

def extract_experience_terms(
    requirement
):
    """
    Extract meaningful terms from an experience requirement.

    Generic employment-duration words are excluded because
    they do not demonstrate the actual type of experience.
    """

    normalized = normalize_text(
        requirement
    )

    tokens = set(
        normalized.split()
    )

    ignored_tokens = {
        "years",
        "year",
        "professional",
        "of",
        "experience",
        "5+",
        "4+",
        "3+",
        "2+",
        "1+",
        "months",
        "month",
        "required",
        "minimum",
        "at",
        "least"
    }

    return {
        token
        for token in tokens
        if token not in ignored_tokens
    }


def experience_requirement_match(
    requirement,
    text
):
    """
    Determine whether experience text provides meaningful
    evidence for a specific experience requirement.

    Exact phrase matches are accepted.

    For multi-word requirements, a generic single-word
    overlap is not sufficient.

    Examples:

        'frontend development'
            requires evidence of frontend + development.

        'business analysis'
            requires evidence of business + analysis.

        'ERP support'
            requires evidence of ERP + support.
    """

    requirement_normalized = normalize_text(
        requirement
    )

    text_normalized = normalize_text(
        text
    )

    if not requirement_normalized:
        return False

    if not text_normalized:
        return False

    # Strongest evidence: exact phrase.
    if requirement_normalized in text_normalized:

        return True

    requirement_terms = extract_experience_terms(
        requirement
    )

    text_tokens = set(
        text_normalized.split()
    )

    if not requirement_terms:

        return False

    # Single-term requirements can be matched directly.
    if len(requirement_terms) == 1:

        return next(
            iter(requirement_terms)
        ) in text_tokens

    # Multi-term experience requirements require
    # at least two meaningful terms to be present.
    matched_terms = (
        requirement_terms
        & text_tokens
    )

    return len(matched_terms) >= 2


def build_experience_text(
    experience
):
    """Build searchable text from a professional experience record."""

    role = experience.get(
        "role",
        ""
    )

    industry = experience.get(
        "industry",
        ""
    )

    areas = experience.get(
        "areas",
        []
    )

    return " ".join([
        str(role),
        str(industry),
        " ".join(
            str(area)
            for area in areas
        )
    ])


def build_project_experience_text(
    project
):
    """Build searchable text from a project experience record."""

    project_name = project.get(
        "project",
        ""
    )

    domain = project.get(
        "domain",
        ""
    )

    technologies = project.get(
        "technologies",
        []
    )

    areas = project.get(
        "areas",
        []
    )

    return " ".join([
        str(project_name),
        str(domain),
        " ".join(
            str(item)
            for item in technologies
        ),
        " ".join(
            str(item)
            for item in areas
        )
    ])


def score_experience(
    job,
    profile
):
    """Compare experience requirements with candidate evidence."""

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

    professional_experience = profile.get(
        "professional_experience",
        []
    )

    project_experience = profile.get(
        "project_experience",
        []
    )

    candidate_domains = {
        normalize_text(item)
        for item in profile.get(
            "domain_experience",
            []
        )
    }

    matched_experience = []
    missing_experience = []

    # ---------------------------------------------------------
    # HELPER: EXTRACT REQUIRED YEARS
    # ---------------------------------------------------------

    def extract_required_years(requirement):

        match = re.search(
            r"(\d+(?:\.\d+)?)\s*\+?\s*years?",
            normalize_text(requirement)
        )

        if match:

            return float(
                match.group(1)
            )

        return None

    # ---------------------------------------------------------
    # HELPER: CALCULATE EXPERIENCE DURATION
    # ---------------------------------------------------------

    def calculate_duration_years(
        start,
        end
    ):

        if not start:

            return 0.0

        try:

            start_date = (
                start[:7]
                + "-01"
            )

            start_year = int(
                start_date[:4]
            )

            start_month = int(
                start_date[5:7]
            )

            if end and normalize_text(end) != "present":

                end_date = (
                    end[:7]
                    + "-01"
                )

                end_year = int(
                    end_date[:4]
                )

                end_month = int(
                    end_date[5:7]
                )

            else:

                from datetime import date

                today = date.today()

                end_year = today.year
                end_month = today.month

            months = (
                (end_year - start_year) * 12
                + (end_month - start_month)
            )

            return max(
                months / 12.0,
                0.0
            )

        except (
            ValueError,
            TypeError
        ):

            return 0.0

    # ---------------------------------------------------------
    # SPECIFIC EXPERIENCE REQUIREMENTS
    # ---------------------------------------------------------

    for requirement in required_experience:

        requirement_normalized = normalize_text(
            requirement
        )

        requirement_tokens = set(
            requirement_normalized.split()
        )

        required_years = extract_required_years(
            requirement
        )

        matched = False

        # -----------------------------------------------------
        # PROFESSIONAL EXPERIENCE
        # -----------------------------------------------------

        for experience in professional_experience:

            role = normalize_text(
                experience.get(
                    "role",
                    ""
                )
            )

            areas = {
                normalize_text(area)
                for area in experience.get(
                    "areas",
                    []
                )
            }

            combined_text = (
                role
                + " "
                + " ".join(areas)
            )

            combined_tokens = set(
                combined_text.split()
            )

            meaningful_tokens = (
                requirement_tokens
                & combined_tokens
            )

            ignored_tokens = {
                "years",
                "year",
                "professional",
                "of",
                "experience",
                "5+",
                "3+",
                "2+",
                "1+"
            }

            meaningful_tokens = {
                token
                for token in meaningful_tokens
                if token not in ignored_tokens
            }

            if not meaningful_tokens:

                continue

            duration_years = calculate_duration_years(
                experience.get("start"),
                experience.get("end")
            )

            if (
                required_years is None
                or duration_years >= required_years
            ):

                matched_experience.append(
                    requirement
                )

                matched = True
                break

        # -----------------------------------------------------
        # PROJECT EXPERIENCE
        # -----------------------------------------------------

        if not matched:

            # Project records generally do not contain dates.
            # Therefore projects can support relevance but
            # cannot independently satisfy a strict duration
            # requirement.

            for project in project_experience:

                project_text = normalize_text(
                    project.get(
                        "project",
                        ""
                    )
                    + " "
                    + " ".join(
                        project.get(
                            "areas",
                            []
                        )
                    )
                )

                project_tokens = set(
                    project_text.split()
                )

                meaningful_tokens = (
                    requirement_tokens
                    & project_tokens
                )

                ignored_tokens = {
                    "years",
                    "year",
                    "professional",
                    "of",
                    "experience",
                    "5+",
                    "3+",
                    "2+",
                    "1+"
                }

                meaningful_tokens = {
                    token
                    for token in meaningful_tokens
                    if token not in ignored_tokens
                }

                if (
                    meaningful_tokens
                    and required_years is None
                ):

                    matched_experience.append(
                        requirement
                    )

                    matched = True
                    break

        if not matched:

            missing_experience.append(
                requirement
            )

    # ---------------------------------------------------------
    # INDUSTRY EXPERIENCE
    # ---------------------------------------------------------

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

            industry_match = False

            for experience in professional_experience:

                experience_industry = normalize_text(
                    experience.get(
                        "industry",
                        ""
                    )
                )

                if (
                    normalized
                    and normalized == experience_industry
                ):

                    industry_match = True
                    break

            if industry_match:

                matched_industries.append(
                    industry
                )

            else:

                missing_industries.append(
                    industry
                )

    # ---------------------------------------------------------
    # EXPERIENCE SCORE
    # ---------------------------------------------------------

    if required_experience:

        experience_score = (
            len(matched_experience)
            / len(required_experience)
        ) * 100

    else:

        experience_score = 100.0

    if required_industries:

        industry_score = (
            len(matched_industries)
            / len(required_industries)
        ) * 100

    else:

        industry_score = 100.0

    if required_experience and required_industries:

        final_score = (
            experience_score * 0.60
            + industry_score * 0.40
        )

    elif required_experience:

        final_score = experience_score

    elif required_industries:

        final_score = industry_score

    else:

        final_score = 100.0

    return {
        "score": round(
            final_score,
            2
        ),
        "required_experience": required_experience,
        "matched_experience": matched_experience,
        "missing_experience": missing_experience,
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


# ---------------------------------------------------------
# LANGUAGE
# ---------------------------------------------------------

def score_languages(
    job,
    profile
):
    """Compare required languages with confirmed proficiency."""

    required_languages = job.get(
        "language_requirements",
        []
    )

    profile_languages = profile.get(
        "languages",
        {}
    )

    if not required_languages:

        return {
            "score": 100.0,
            "matched": [],
            "missing": [],
            "not_confirmed": []
        }

    matched = []
    missing = []
    not_confirmed = []

    confirmed_statuses = {
        "professional",
        "fluent",
        "native",
        "advanced"
    }

    for language in required_languages:

        normalized = normalize_text(
            language
        )

        candidate_language = None

        for profile_language in profile_languages.keys():

            if normalize_text(
                profile_language
            ) == normalized:

                candidate_language = profile_language

                break

        if candidate_language is None:

            missing.append(
                language
            )

            continue

        language_details = profile_languages.get(
            candidate_language,
            {}
        )

        status = normalize_text(
            language_details.get(
                "status",
                ""
            )
        )

        if status in confirmed_statuses:

            matched.append(
                language
            )

        else:

            not_confirmed.append(
                language
            )

        total_required = len(
        required_languages
    )

    confirmed_count = len(
        matched
    )

    missing_count = len(
        missing
    )

    not_confirmed_count = len(
        not_confirmed
    )

    score = (
        (
            confirmed_count
            + (
                not_confirmed_count
                * 0.50
            )
        )
        / total_required
    ) * 100

    return {
        "score": round(
            score,
            2
        ),
        "matched": matched,
        "missing": missing,
        "not_confirmed": not_confirmed
    }


# ---------------------------------------------------------
# OVERALL SCORE
# ---------------------------------------------------------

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


# ---------------------------------------------------------
# REPORT GENERATION
# ---------------------------------------------------------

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

    if (
        language["missing"]
        or language["not_confirmed"]
    ):

        potential_risks.append(
            "One or more required languages are not confirmed."
        )

    if experience["missing_experience"]:

        potential_risks.append(
            "One or more required experience statements "
            "are not confirmed."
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


# ---------------------------------------------------------
# FILE OUTPUT
# ---------------------------------------------------------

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


# ---------------------------------------------------------
# MAIN
# ---------------------------------------------------------

def main():
    """Run the Job Fit Engine."""

    parser = argparse.ArgumentParser(
        description="JobHunter AI - Job Fit Engine"
    )

    parser.add_argument(
        "job_path",
        nargs="?",
        default=str(
            JOB_PATH
        ),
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

