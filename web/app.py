import sys
from pathlib import Path
from collections import Counter

from flask import Flask, render_template, request


# ---------------------------------------------------------
# Project root
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# ---------------------------------------------------------
# JobHunter AI imports
# ---------------------------------------------------------

from src.collectors.eures_collector import EURESJobCollector
from src.collectors.canada_jobbank_collector import CanadaJobBankCollector


# ---------------------------------------------------------
# Flask application
# ---------------------------------------------------------

app = Flask(__name__)


# ---------------------------------------------------------
# Analytics
# ---------------------------------------------------------

def build_analytics(jobs):
    """
    Build dashboard analytics from normalized jobs.
    """

    total_jobs = len(jobs)

    employers = [
        job.get("employer", {}).get(
            "name",
            "Unknown employer"
        )
        for job in jobs
    ]

    countries = [
        job.get("location", {}).get(
            "country",
            "Unknown"
        )
        for job in jobs
    ]

    sources = [
        job.get("source", {}).get(
            "name",
            "Unknown"
        )
        for job in jobs
    ]

    titles = [
        job.get("position", {}).get(
            "title",
            "Untitled position"
        )
        for job in jobs
    ]


    # -----------------------------------------------------
    # Counts
    # -----------------------------------------------------

    unique_employers = len(
        set(employers)
    )

    unique_countries = len(
        set(countries)
    )

    unique_sources = len(
        set(sources)
    )


    # -----------------------------------------------------
    # Frequency analysis
    # -----------------------------------------------------

    employer_counts = Counter(
        employers
    )

    country_counts = Counter(
        countries
    )

    source_counts = Counter(
        sources
    )

    title_counts = Counter(
        titles
    )


    # -----------------------------------------------------
    # Top employers
    # -----------------------------------------------------

    top_employers = (
        employer_counts
        .most_common(10)
    )


    # -----------------------------------------------------
    # Country distribution
    # -----------------------------------------------------

    country_distribution = (
        country_counts
        .most_common(10)
    )


    # -----------------------------------------------------
    # Source distribution
    # -----------------------------------------------------

    source_distribution = (
        source_counts
        .most_common(10)
    )


    # -----------------------------------------------------
    # Job-title distribution
    # -----------------------------------------------------

    title_distribution = (
        title_counts
        .most_common(10)
    )


    return {
        "total_jobs": total_jobs,

        "unique_employers":
            unique_employers,

        "unique_countries":
            unique_countries,

        "unique_sources":
            unique_sources,

        "top_employers":
            top_employers,

        "country_distribution":
            country_distribution,

        "source_distribution":
            source_distribution,

        "title_distribution":
            title_distribution
    }


# ---------------------------------------------------------
# Main dashboard
# ---------------------------------------------------------

@app.route("/", methods=["GET", "POST"])
def index():

    jobs = []

    role = "Business Analyst"
    country = "Germany"
    limit = 20

    error = None

    searched = False


    # -----------------------------------------------------
    # Search
    # -----------------------------------------------------

    if request.method == "POST":

        searched = True

        role = request.form.get(
            "role",
            "Business Analyst"
        ).strip()

        country = request.form.get(
            "country",
            "Germany"
        ).strip()


        try:

            limit = int(
                request.form.get(
                    "limit",
                    20
                )
            )

        except ValueError:

            limit = 20


        if not role:
            role = "Business Analyst"


        if not country:
            country = "Germany"


        if limit < 1:
            limit = 20


        if limit > 100:
            limit = 100


        # -------------------------------------------------
        # EURES collector
        # -------------------------------------------------

        try:

            if country.lower() == "canada":
                collector = CanadaJobBankCollector()
            else:
                collector = EURESJobCollector()

            jobs = collector.search(
                {
                    "role": role,
                    "country": country,
                    "limit": limit
                }
            )

        except Exception as exc:

            error = str(exc)


    # -----------------------------------------------------
    # Build analytics
    # -----------------------------------------------------

    analytics = build_analytics(
        jobs
    )


    # -----------------------------------------------------
    # Render dashboard
    # -----------------------------------------------------

    return render_template(
        "index.html",

        jobs=jobs,

        analytics=analytics,

        role=role,

        country=country,

        limit=limit,

        error=error,

        searched=searched
    )


# ---------------------------------------------------------
# Application entry point
# ---------------------------------------------------------

if __name__ == "__main__":

    print()
    print(
        "JobHunter AI - Analytics Dashboard"
    )
    print("=" * 50)
    print()

    print(
        "Starting Flask..."
    )

    print(
        "Open your browser at:"
    )

    print(
        "http://127.0.0.1:5000"
    )

    print()


    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        use_reloader=False
    )