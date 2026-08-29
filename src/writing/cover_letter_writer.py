import argparse
import json
import re
from datetime import date
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

PROFILE_PATH = PROJECT_ROOT / "config" / "career_profile.json"
DEFAULT_JOB_PATH = PROJECT_ROOT / "data" / "normalized_test_job.json"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "data" / "cover_letters"


# ---------------------------------------------------------
# FILE UTILITIES
# ---------------------------------------------------------

def load_json(file_path):
    """Load JSON data from a file."""

    with open(
        file_path,
        "r",
        encoding="utf-8"
    ) as file:
        return json.load(file)


def normalize_text(value):
    """Normalize text for matching."""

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


# ---------------------------------------------------------
# JOB INFORMATION
# ---------------------------------------------------------

def get_job_title(job):
    """Return the job title."""

    return (
        job.get(
            "position",
            {}
        ).get(
            "title"
        )
        or "the advertised position"
    )


def get_employer(job):
    """Return employer name."""

    return (
        job.get(
            "employer",
            {}
        ).get(
            "name"
        )
        or "the organisation"
    )


def get_location(job):
    """Return a readable job location."""

    location = job.get(
        "location",
        {}
    )

    if isinstance(
        location,
        dict
    ):

        city = location.get(
            "city"
        )

        country = location.get(
            "country"
        )

        if city and country:
            return f"{city}, {country}"

        if country:
            return country

        if city:
            return city

    return ""


def get_requirements(job):
    """Extract job requirements."""

    requirements = job.get(
        "requirements",
        {}
    )

    if not isinstance(
        requirements,
        dict
    ):
        requirements = {}

    technical = requirements.get(
        "technical_skills",
        []
    )

    business = requirements.get(
        "business_skills",
        []
    )

    experience = requirements.get(
        "experience",
        []
    )

    industries = requirements.get(
        "industry_experience",
        []
    )

    education = requirements.get(
        "education",
        []
    )

    languages = job.get(
        "language_requirements",
        []
    )

    return {
        "technical_skills": technical,
        "business_skills": business,
        "experience": experience,
        "industry_experience": industries,
        "education": education,
        "languages": languages
    }


# ---------------------------------------------------------
# PROFILE INFORMATION
# ---------------------------------------------------------

def build_candidate_skill_set(profile):
    """Build a searchable set of candidate skills."""

    skills = set()

    technical = profile.get(
        "technical_skills",
        {}
    )

    if isinstance(
        technical,
        dict
    ):

        for category_values in technical.values():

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

    for project in profile.get(
        "project_experience",
        []
    ):

        for technology in project.get(
            "technologies",
            []
        ):

            skills.add(
                normalize_text(technology)
            )

        for area in project.get(
            "areas",
            []
        ):

            skills.add(
                normalize_text(area)
            )

    return skills


def get_profile_evidence(profile):
    """Return explicit skill evidence."""

    evidence = {}

    for skill, details in profile.get(
        "skill_evidence",
        {}
    ).items():

        evidence[
            normalize_text(skill)
        ] = details

    return evidence


def find_matching_skills(
    requirements,
    candidate_skills
):
    """Find direct and partial skill matches."""

    matches = []

    for requirement in requirements:

        requirement_normalized = normalize_text(
            requirement
        )

        if not requirement_normalized:
            continue

        # Direct match.
        if requirement_normalized in candidate_skills:

            matches.append(
                requirement
            )

            continue

        # Partial match.
        for candidate_skill in candidate_skills:

            if (
                requirement_normalized in candidate_skill
                or candidate_skill in requirement_normalized
            ):

                matches.append(
                    requirement
                )

                break

    # Preserve order while removing duplicates.
    unique_matches = []

    seen = set()

    for match in matches:

        normalized = normalize_text(
            match
        )

        if normalized not in seen:

            seen.add(
                normalized
            )

            unique_matches.append(
                match
            )

    return unique_matches


# ---------------------------------------------------------
# CANDIDATE EXPERIENCE
# ---------------------------------------------------------

def get_career_summary(profile):
    """Return candidate career summary."""

    return (
        profile.get(
            "candidate",
            {}
        ).get(
            "career_summary",
            ""
        )
    )


def get_relevant_experience(profile):
    """
    Identify experience areas relevant to the
    advertised position.
    """

    experience = []

    for item in profile.get(
        "professional_experience",
        []
    ):

        role = item.get(
            "role",
            ""
        )

        areas = item.get(
            "areas",
            []
        )

        experience.append({
            "role": role,
            "organisation": item.get(
                "organisation",
                ""
            ),
            "areas": areas
        })

    return experience


def select_experience_areas(
    profile,
    matched_skills
):
    """Select experience statements relevant to the job."""

    selected = []

    matched_normalized = {
        normalize_text(skill)
        for skill in matched_skills
    }

    for experience in get_relevant_experience(
        profile
    ):

        relevant_areas = []

        for area in experience["areas"]:

            area_normalized = normalize_text(
                area
            )

            for matched in matched_normalized:

                if (
                    matched in area_normalized
                    or area_normalized in matched
                ):

                    relevant_areas.append(
                        area
                    )

                    break

        if relevant_areas:

            selected.append({
                "role": experience["role"],
                "organisation": experience[
                    "organisation"
                ],
                "areas": relevant_areas
            })

    return selected


# ---------------------------------------------------------
# LETTER CONTENT
# ---------------------------------------------------------

def build_header(profile):
    """Build candidate header."""

    candidate = profile.get(
        "candidate",
        {}
    )

    name = candidate.get(
        "name",
        ""
    )

    location = candidate.get(
        "location",
        ""
    )

    email = profile.get(
        "contact",
        {}
    ).get(
        "email",
        "bhuleb12@gmail.com"
    )

    phone = profile.get(
        "contact",
        {}
    ).get(
        "phone",
        "+27697083334"
    )

    linkedin = profile.get(
        "contact",
        {}
    ).get(
        "linkedin",
        "www.linkedin.com/in/blessing-taurai-chikowore-78796b18a"
    )

    lines = [
        name,
        "",
        location,
        "",
        f"{email} | {phone}",
        "",
        linkedin,
        "",
        date.today().strftime(
            "%d %B %Y"
        )
    ]

    return "\n".join(
        lines
    )


def build_opening(
    job_title
):
    """Build the opening paragraph."""

    return (
        f"I am writing to express my interest in the "
        f"{job_title} position. My background spans business "
        f"and systems analysis, enterprise systems support, "
        f"ERP solutions, business intelligence, data analytics "
        f"and digital transformation."
    )


def build_alignment_paragraph(
    job_title,
    matched_skills,
    relevant_experience,
    profile
):
    """Build the main job-alignment paragraph."""

    summary = get_career_summary(
        profile
    )

    if matched_skills:

        if len(matched_skills) == 1:

            skill_text = matched_skills[0]

        elif len(matched_skills) == 2:

            skill_text = (
                f"{matched_skills[0]} and "
                f"{matched_skills[1]}"
            )

        else:

            skill_text = (
                ", ".join(
                    matched_skills[:3]
                )
                + ", and related areas"
            )

        paragraph = (
            f"The opportunity particularly interests me because "
            f"it aligns with my experience in {skill_text}. "
            f"I have worked across business and technology "
            f"environments to understand requirements, analyse "
            f"processes and data, document solutions, and support "
            f"the implementation and improvement of enterprise "
            f"systems."
        )

    else:

        paragraph = (
            f"The opportunity particularly interests me because "
            f"it brings together business analysis, technology "
            f"and stakeholder-focused problem solving. "
            f"{summary} I have worked across business and "
            f"technology environments to understand requirements, "
            f"analyse processes and data, document solutions, "
            f"and support the implementation and improvement "
            f"of enterprise systems."
        )

    return paragraph


def build_evidence_paragraph(
    relevant_experience,
    matched_skills
):
    """Build a concise evidence paragraph."""

    if not relevant_experience:

        return (
            "My experience includes working with enterprise "
            "systems, business processes, data and technology "
            "to support practical business outcomes. I am "
            "comfortable working across technical and business "
            "teams and translating operational needs into "
            "practical solutions."
        )

    strongest = relevant_experience[:2]

    statements = []

    for experience in strongest:

        role = experience["role"]

        organisation = experience[
            "organisation"
        ]

        areas = experience[
            "areas"
        ]

        if areas:

            if len(areas) == 1:

                area_text = areas[0]

            elif len(areas) == 2:

                area_text = (
                    f"{areas[0]} and "
                    f"{areas[1]}"
                )

            else:

                area_text = (
                    ", ".join(
                        areas[:3]
                    )
                    + ", and related activities"
                )

            statements.append(
                f"In my role as {role} at {organisation}, "
                f"I have worked on {area_text}."
            )

    if not statements:

        return (
            "My experience includes working across business "
            "and technology environments to support systems, "
            "data and business processes."
        )

    return " ".join(
        statements
    )


def build_closing(
    employer
):
    """Build closing paragraph."""

    return (
        f"I would welcome the opportunity to contribute to "
        f"{employer} and bring my combination of business "
        f"analysis, enterprise systems and data experience "
        f"to the team."
    )


# ---------------------------------------------------------
# COVER LETTER GENERATION
# ---------------------------------------------------------

def generate_cover_letter(
    profile,
    job
):
    """Generate a tailored cover letter."""

    job_title = get_job_title(
        job
    )

    employer = get_employer(
        job
    )

    location = get_location(
        job
    )

    requirements = get_requirements(
        job
    )

    candidate_skills = build_candidate_skill_set(
        profile
    )

    all_requirements = (
        requirements["technical_skills"]
        + requirements["business_skills"]
        + requirements["industry_experience"]
    )

    matched_skills = find_matching_skills(
        all_requirements,
        candidate_skills
    )

    relevant_experience = select_experience_areas(
        profile,
        matched_skills
    )

    header = build_header(
        profile
    )

    address_lines = [
        employer
    ]

    if location:

        address_lines.append(
            location
        )

    recipient_block = "\n".join(
        address_lines
    )

    re_line = (
        f"Re: {job_title}"
    )

    opening = build_opening(
        job_title
    )

    alignment = build_alignment_paragraph(
        job_title,
        matched_skills,
        relevant_experience,
        profile
    )

    evidence = build_evidence_paragraph(
        relevant_experience,
        matched_skills
    )

    closing = build_closing(
        employer
    )

    letter = "\n\n".join([
        header,
        recipient_block,
        re_line,
        "Dear Hiring Manager,",
        opening,
        alignment,
        evidence,
        closing,
        "Kind Regards,\n\n"
        + profile.get(
            "candidate",
            {}
        ).get(
            "name",
            "Blessing Taurai Chikowore"
        )
    ])

    return letter


# ---------------------------------------------------------
# OUTPUT
# ---------------------------------------------------------

def build_output_path(
    job_path,
    output_path
):
    """Build output filename."""

    if output_path:

        output_path = Path(
            output_path
        )

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        return output_path

    DEFAULT_OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    job = load_json(
        job_path
    )

    job_id = job.get(
        "job_id",
        job_path.stem
    )

    return (
        DEFAULT_OUTPUT_DIR
        / f"{job_id}_cover_letter.txt"
    )


def save_cover_letter(
    letter,
    output_path
):
    """Save generated cover letter."""

    with open(
        output_path,
        "w",
        encoding="utf-8"
    ) as file:

        file.write(
            letter
        )


# ---------------------------------------------------------
# MAIN
# ---------------------------------------------------------

def main():
    """Run the Cover Letter Writer."""

    parser = argparse.ArgumentParser(
        description=(
            "JobHunter AI - Tailored Cover Letter Writer"
        )
    )

    parser.add_argument(
        "job_path",
        nargs="?",
        default=str(
            DEFAULT_JOB_PATH
        ),
        help=(
            "Path to a normalized job JSON file"
        )
    )

    parser.add_argument(
        "--output",
        default=None,
        help=(
            "Output path for the generated cover letter"
        )
    )

    args = parser.parse_args()

    job_path = Path(
        args.job_path
    )

    if not job_path.is_absolute():

        job_path = (
            PROJECT_ROOT
            / job_path
        )

    print()
    print(
        "JobHunter AI - Cover Letter Writer"
    )

    print(
        "=" * 45
    )

    print()

    print(
        "Loading candidate profile..."
    )

    profile = load_json(
        PROFILE_PATH
    )

    print(
        "Candidate:",
        profile.get(
            "candidate",
            {}
        ).get(
            "name"
        )
    )

    print()

    print(
        "Loading job..."
    )

    job = load_json(
        job_path
    )

    print(
        "Job:",
        get_job_title(
            job
        )
    )

    print(
        "Employer:",
        get_employer(
            job
        )
    )

    print()

    print(
        "Analysing job requirements..."
    )

    requirements = get_requirements(
        job
    )

    candidate_skills = build_candidate_skill_set(
        profile
    )

    all_requirements = (
        requirements["technical_skills"]
        + requirements["business_skills"]
        + requirements["industry_experience"]
    )

    matched_skills = find_matching_skills(
        all_requirements,
        candidate_skills
    )

    print(
        "Relevant matches:",
        len(matched_skills)
    )

    if matched_skills:

        for skill in matched_skills:

            print(
                "  -",
                skill
            )

    print()

    print(
        "Generating tailored cover letter..."
    )

    letter = generate_cover_letter(
        profile,
        job
    )

    output_path = build_output_path(
        job_path,
        args.output
    )

    save_cover_letter(
        letter,
        output_path
    )

    print()

    print(
        letter
    )

    print()

    print(
        "Cover letter saved:",
        output_path
    )

    return 0


if __name__ == "__main__":

    raise SystemExit(
        main()
    )