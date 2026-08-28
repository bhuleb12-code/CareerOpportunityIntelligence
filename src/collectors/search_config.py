import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

PROFILE_PATH = PROJECT_ROOT / "config" / "career_profile.json"


def load_profile():
    """Load the candidate career profile."""

    with open(
        PROFILE_PATH,
        "r",
        encoding="utf-8"
    ) as file:
        return json.load(file)


def build_search_config(profile):
    """
    Build a candidate-driven search configuration
    from the career profile.
    """

    target_roles = profile.get(
        "target_roles",
        []
    )

    target_locations = profile.get(
        "target_locations",
        []
    )

    technical_skills = []

    for skills in profile.get(
        "technical_skills",
        {}
    ).values():

        technical_skills.extend(skills)

    domain_experience = profile.get(
        "domain_experience",
        []
    )

    return {
        "roles": target_roles,
        "locations": target_locations,
        "technical_skills": technical_skills,
        "domains": domain_experience
    }


def main():

    profile = load_profile()

    search_config = build_search_config(
        profile
    )

    print(
        "JobHunter AI - Search Configuration"
    )
    print("=" * 40)

    print(
        "Candidate:",
        profile["candidate"]["name"]
    )

    print(
        "Target roles:",
        len(search_config["roles"])
    )

    print(
        "Target locations:",
        len(search_config["locations"])
    )

    print(
        "Technical skills:",
        len(search_config["technical_skills"])
    )

    print(
        "Domains:",
        len(search_config["domains"])
    )


if __name__ == "__main__":
    main()