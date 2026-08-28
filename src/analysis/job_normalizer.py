import json
import sys
from pathlib import Path
from datetime import datetime, timezone


PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = PROJECT_ROOT / "data" / "job_schema.json"


def load_json(file_path):
    """Load a JSON file."""
    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def load_schema():
    """Load the standard job schema."""
    return load_json(SCHEMA_PATH)


def normalize_job(raw_job):
    """
    Convert a raw job dictionary into the JobHunter
    standard job structure.
    """

    schema = load_schema()

    # Create a fresh copy so the schema itself is not modified.
    job = json.loads(json.dumps(schema["job"]))

    source = raw_job.get("source", {})
    employer = raw_job.get("employer", {})
    position = raw_job.get("position", {})
    location = raw_job.get("location", {})
    salary = raw_job.get("salary", {})
    requirements = raw_job.get("requirements", {})
    application = raw_job.get("application", {})

    job["job_id"] = raw_job.get("job_id", "")

    job["source"]["name"] = source.get("name", "")
    job["source"]["type"] = source.get("type", "")
    job["source"]["url"] = source.get("url", "")
    job["source"]["collected_at"] = source.get(
        "collected_at",
        datetime.now(timezone.utc).isoformat()
    )

    job["employer"]["name"] = employer.get("name", "")
    job["employer"]["industry"] = employer.get("industry", "")
    job["employer"]["company_url"] = employer.get(
        "company_url", ""
    )

    job["position"]["title"] = position.get("title", "")
    job["position"]["employment_type"] = position.get(
        "employment_type", ""
    )
    job["position"]["contract_type"] = position.get(
        "contract_type", ""
    )
    job["position"]["seniority"] = position.get(
        "seniority", ""
    )
    job["position"]["department"] = position.get(
        "department", ""
    )

    job["location"]["city"] = location.get("city", "")
    job["location"]["region"] = location.get("region", "")
    job["location"]["country"] = location.get("country", "")
    job["location"]["remote"] = location.get("remote", False)
    job["location"]["hybrid"] = location.get("hybrid", False)
    job["location"]["relocation_support"] = location.get(
        "relocation_support", False
    )

    job["language_requirements"] = raw_job.get(
        "language_requirements", []
    )

    job["salary"]["currency"] = salary.get("currency", "")
    job["salary"]["minimum"] = salary.get("minimum")
    job["salary"]["maximum"] = salary.get("maximum")
    job["salary"]["period"] = salary.get("period", "")

    job["requirements"]["education"] = requirements.get(
        "education", []
    )
    job["requirements"]["experience"] = requirements.get(
        "experience", []
    )
    job["requirements"]["technical_skills"] = requirements.get(
        "technical_skills", []
    )
    job["requirements"]["business_skills"] = requirements.get(
        "business_skills", []
    )
    job["requirements"]["industry_experience"] = requirements.get(
        "industry_experience", []
    )
    job["requirements"]["certifications"] = requirements.get(
        "certifications", []
    )
    job["requirements"]["languages"] = requirements.get(
        "languages", []
    )

    job["responsibilities"] = raw_job.get(
        "responsibilities", []
    )

    job["benefits"] = raw_job.get(
        "benefits", []
    )

    job["description"] = raw_job.get(
        "description", ""
    )

    job["application"]["url"] = application.get(
        "url", ""
    )
    job["application"]["deadline"] = application.get(
        "deadline", ""
    )
    job["application"]["application_method"] = application.get(
        "application_method", ""
    )

    return job


def save_json(data, file_path):
    """Save data as formatted JSON."""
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


def main():

    print("JobHunter AI - Job Normalizer")
    print("=" * 40)

    if len(sys.argv) != 2:
        print()
        print("Usage:")
        print(
            "python src\\analysis\\job_normalizer.py "
            "data\\<job_file>.json"
        )
        sys.exit(1)

    input_path = Path(sys.argv[1])

    if not input_path.is_absolute():
        input_path = PROJECT_ROOT / input_path

    if not input_path.exists():
        print()
        print("ERROR: Input file not found.")
        print("Input:", input_path)
        sys.exit(1)

    output_path = (
        input_path.parent
        / f"{input_path.stem}_normalized.json"
    )

    print("Loading raw job...")
    raw_job = load_json(input_path)

    print("Normalizing job...")
    normalized_job = normalize_job(raw_job)

    print("Saving normalized job...")
    save_json(
        normalized_job,
        output_path
    )

    print()
    print("Normalization successful.")
    print("Input :", input_path)
    print("Output:", output_path)
    print("Job ID:", normalized_job["job_id"])
    print("Title :", normalized_job["position"]["title"])
    print("Employer:", normalized_job["employer"]["name"])


if __name__ == "__main__":
    main()