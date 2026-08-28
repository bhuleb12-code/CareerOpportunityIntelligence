import re


TECHNICAL_SKILLS = {
    "Python": [
        r"\bpython\b"
    ],
    "SQL": [
        r"\bsql\b"
    ],
    "DAX": [
        r"\bdax\b"
    ],
    "Power BI": [
        r"\bpower\s*bi\b"
    ],
    "Tableau": [
        r"\btableau\b"
    ],
    "Databricks": [
        r"\bdatabricks\b"
    ],
    "Spark SQL": [
        r"\bspark\s*sql\b"
    ],
    "Semantic Modelling": [
        r"\bsemantic\s+modell?ing\b"
    ],
    "Data Modelling": [
        r"\bdata\s+modell?ing\b"
    ],
    "BPMN": [
        r"\bbpmn\b"
    ],
    "Jira": [
        r"\bjira\b"
    ],
    "Confluence": [
        r"\bconfluence\b"
    ],
    "Camunda": [
        r"\bcamunda\b"
    ],
    "SAP": [
        r"\bsap\b"
    ],
    "SAP S/4HANA": [
        r"\bsap\s+s/4hana\b",
        r"\bs/4hana\b"
    ],
    ".NET": [
        r"\.net\b"
    ],
    "C#": [
        r"\bc#\b"
    ],
    "Java": [
        r"\bjava\b"
    ]
}


BUSINESS_SKILLS = {
    "Business Analysis": [
        r"\bbusiness\s+analys(?:t|is)\b"
    ],
    "Requirements Analysis": [
        r"\brequirements?\b"
    ],
    "Stakeholder Management": [
        r"\bstakeholders?\b"
    ],
    "Process Analysis": [
        r"\bprocess\s+(?:analysis|analysing|model(?:ling|ing))\b"
    ],
    "Project Management": [
        r"\bproject\s+management\b"
    ],
    "Strategic Thinking": [
        r"\bstrategically\b",
        r"\bstrategic\s+thinking\b"
    ],
    "Communication": [
        r"\bcommunication\s+skills?\b",
        r"\bcommunicat(?:e|ion|ing)\b"
    ],
    "Data-driven Decision Making": [
        r"\bdata[-\s]driven\b",
        r"\bdata[-\s]driven\s+decisions?\b"
    ],
    "Cross-functional Collaboration": [
        r"\bcross[-\s]functional\b"
    ],
    "Training": [
        r"\btraining\b"
    ]
}


INDUSTRIES = {
    "Manufacturing": [
        r"\bmanufactur(?:ing|e)\b",
        r"\bproduktion\b"
    ],
    "Insurance": [
        r"\binsurance\b",
        r"\bversicherung\b"
    ],
    "Healthcare": [
        r"\bhealthcare\b",
        r"\bgesundheit\b"
    ],
    "Finance": [
        r"\bfinance\b",
        r"\bfinancial\b",
        r"\bfinanz\b"
    ],
    "Automotive": [
        r"\bautomotive\b"
    ],
    "Aviation": [
        r"\baviation\b",
        r"\bairline\b"
    ]
}


LANGUAGES = {
    "German": [
        r"\bgerman\b",
        r"\bdeutsch\b",
        r"\bde\b"
    ],
    "English": [
        r"\benglish\b",
        r"\benglisch\b"
    ],
    "French": [
        r"\bfrench\b",
        r"\bfranzösisch\b"
    ],
    "Dutch": [
        r"\bdutch\b",
        r"\bniederländisch\b"
    ],
    "Norwegian": [
        r"\bnorwegian\b"
    ],
    "Swedish": [
        r"\bswedish\b"
    ]
}


def clean_text(text):
    """Convert simple HTML into readable text."""

    text = text or ""

    text = re.sub(
        r"<br\s*/?>",
        "\n",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(
        r"<[^>]+>",
        " ",
        text
    )

    text = text.replace(
        "&amp;",
        "&"
    )

    text = text.replace(
        "&nbsp;",
        " "
    )

    return re.sub(
        r"\s+",
        " ",
        text
    ).strip()


def find_matches(text, patterns):
    """Return True when any pattern matches."""

    for pattern in patterns:
        if re.search(
            pattern,
            text,
            flags=re.IGNORECASE
        ):
            return True

    return False


def extract_skills(text, skill_dictionary):
    """Extract known skills from job text."""

    matches = []

    for skill, patterns in skill_dictionary.items():

        if find_matches(
            text,
            patterns
        ):
            matches.append(skill)

    return matches


def extract_experience(text):
    """Extract explicit years-of-experience requirements."""

    patterns = [
        r"\b(\d+)\+?\s*years?\s+(?:of\s+)?experience\b",
        r"\bexperience\s+of\s+(\d+)\+?\s*years?\b"
    ]

    matches = []

    for pattern in patterns:

        for match in re.finditer(
            pattern,
            text,
            flags=re.IGNORECASE
        ):

            years = match.group(1)

            matches.append(
                f"{years}+ years experience"
            )

    return list(
        dict.fromkeys(matches)
    )


def extract_languages(text):
    """Extract language requirements."""

    matches = []

    for language, patterns in LANGUAGES.items():

        if find_matches(
            text,
            patterns
        ):
            matches.append(language)

    return matches


def extract_industries(text):
    """Extract industry/domain experience."""

    matches = []

    for industry, patterns in INDUSTRIES.items():

        if find_matches(
            text,
            patterns
        ):
            matches.append(industry)

    return matches


def extract_requirements(job):
    """
    Extract structured requirements from a
    collected JobHunter-AI job.
    """

    description = clean_text(
        job.get(
            "description",
            ""
        )
    )

    requirements = job.get(
        "requirements",
        {}
    )

    requirements["technical_skills"] = (
        extract_skills(
            description,
            TECHNICAL_SKILLS
        )
    )

    requirements["business_skills"] = (
        extract_skills(
            description,
            BUSINESS_SKILLS
        )
    )

    requirements["experience"] = (
        extract_experience(
            description
        )
    )

    requirements["languages"] = (
        extract_languages(
            description
        )
    )

    requirements["industry_experience"] = (
        extract_industries(
            description
        )
    )

    job["requirements"] = requirements

    return job


if __name__ == "__main__":

    import json
    import sys

    if len(sys.argv) != 2:

        print(
            "Usage:"
        )

        print(
            "python "
            "src\\analysis\\job_requirement_extractor.py "
            "<job.json>"
        )

        raise SystemExit(1)

    input_path = sys.argv[1]

    with open(
        input_path,
        "r",
        encoding="utf-8"
    ) as file:

        job = json.load(file)

    job = extract_requirements(
        job
    )

    print(
        json.dumps(
            job["requirements"],
            indent=2,
            ensure_ascii=False
        )
    )