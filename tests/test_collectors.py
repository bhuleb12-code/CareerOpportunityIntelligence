from src.collectors.collector_manager import CollectorManager
from src.collectors.mock_collector import MockJobCollector


def test_mock_collector_has_required_interface():
    """
    Verify that the mock collector follows the
    BaseJobCollector interface.
    """

    collector = MockJobCollector()

    assert collector.name == "Mock Job Source"

    jobs = collector.search(
        {
            "role": "Business Analyst",
            "country": "Germany"
        }
    )

    assert isinstance(jobs, list)
    assert len(jobs) > 0

    job = jobs[0]

    assert job["position"]["title"] == "Business Analyst"
    assert job["employer"]["name"]
    assert job["source"]["name"]


def test_collector_manager_registers_collectors():
    """
    Verify that collectors can be registered with
    the CollectorManager.
    """

    manager = CollectorManager()

    collector = MockJobCollector()

    manager.register(
        collector
    )

    assert manager.list_collectors() == [
        "Mock Job Source"
    ]


def test_collector_manager_searches_all_collectors():
    """
    Verify that the manager searches every registered
    collector and combines valid results.
    """

    manager = CollectorManager()

    german_collector = MockJobCollector(
        source_name="German Jobs"
    )

    international_collector = MockJobCollector(
        source_name="International Jobs"
    )

    manager.register(
        german_collector
    )

    manager.register(
        international_collector
    )

    jobs = manager.search_all(
        {
            "role": "Business Analyst",
            "country": "Germany"
        }
    )

    assert len(jobs) == 2

    sources = [
        job["source"]["name"]
        for job in jobs
    ]

    assert "German Jobs" in sources
    assert "International Jobs" in sources


def test_collector_manager_rejects_invalid_collector():
    """
    Verify that the manager prevents objects that do
    not implement the BaseJobCollector interface.
    """

    manager = CollectorManager()

    class InvalidCollector:
        pass

    try:
        manager.register(
            InvalidCollector()
        )

        assert False, (
            "CollectorManager accepted an invalid collector."
        )

    except TypeError:
        assert True


def test_collector_validation_rejects_incomplete_job():
    """
    Verify that invalid job records are rejected before
    entering the combined collector results.
    """

    collector = MockJobCollector()

    valid_job = collector.search(
        {
            "role": "Business Analyst",
            "country": "Germany"
        }
    )[0]

    assert collector.validate_result(
        valid_job
    ) is True

    invalid_job = {
        "job_id": "INVALID-001",
        "position": {},
        "employer": {},
        "source": {}
    }

    assert collector.validate_result(
        invalid_job
    ) is False