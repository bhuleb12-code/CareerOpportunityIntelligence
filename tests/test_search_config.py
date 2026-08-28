from src.collectors.search_config import build_search_config


def test_search_config_uses_candidate_target_roles():
    """
    Verify that target roles from the candidate profile
    are included in the search configuration.
    """

    profile = {
        "target_roles": [
            "Business Analyst",
            "Systems Analyst",
            "Data Analyst"
        ],
        "target_locations": [],
        "technical_skills": {},
        "domain_experience": []
    }

    search_config = build_search_config(
        profile
    )

    assert search_config["roles"] == [
        "Business Analyst",
        "Systems Analyst",
        "Data Analyst"
    ]


def test_search_config_uses_candidate_target_locations():
    """
    Verify that target locations from the candidate
    profile are included in the search configuration.
    """

    profile = {
        "target_roles": [],
        "target_locations": [
            "Germany",
            "Netherlands",
            "Norway"
        ],
        "technical_skills": {},
        "domain_experience": []
    }

    search_config = build_search_config(
        profile
    )

    assert search_config["locations"] == [
        "Germany",
        "Netherlands",
        "Norway"
    ]


def test_search_config_flattens_technical_skills():
    """
    Verify that technical skills from different
    categories are combined into one searchable list.
    """

    profile = {
        "target_roles": [],
        "target_locations": [],
        "technical_skills": {
            "programming": [
                "Python",
                "C#"
            ],
            "databases": [
                "SQL",
                "MySQL"
            ],
            "business_intelligence": [
                "Power BI",
                "Tableau"
            ]
        },
        "domain_experience": []
    }

    search_config = build_search_config(
        profile
    )

    assert search_config["technical_skills"] == [
        "Python",
        "C#",
        "SQL",
        "MySQL",
        "Power BI",
        "Tableau"
    ]


def test_search_config_uses_domain_experience():
    """
    Verify that domain experience is included in
    the search configuration.
    """

    profile = {
        "target_roles": [],
        "target_locations": [],
        "technical_skills": {},
        "domain_experience": [
            "Manufacturing",
            "ERP",
            "Business Intelligence"
        ]
    }

    search_config = build_search_config(
        profile
    )

    assert search_config["domains"] == [
        "Manufacturing",
        "ERP",
        "Business Intelligence"
    ]


def test_search_config_handles_missing_profile_fields():
    """
    Verify that missing optional profile fields produce
    empty search criteria rather than an exception.
    """

    profile = {}

    search_config = build_search_config(
        profile
    )

    assert search_config["roles"] == []
    assert search_config["locations"] == []
    assert search_config["technical_skills"] == []
    assert search_config["domains"] == []