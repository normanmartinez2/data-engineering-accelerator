"""Fail rather than silently skip Spark tests in mandatory validation runs."""
import os
import importlib.util
import pytest


def pytest_sessionstart(session):
    if os.environ.get("REQUIRE_SPARK") == "1" and importlib.util.find_spec("pyspark") is None:
        pytest.exit("REQUIRE_SPARK=1 but PySpark is unavailable", returncode=1)


def pytest_sessionfinish(session, exitstatus):
    if os.environ.get("REQUIRE_SPARK") != "1":
        return
    reporter = session.config.pluginmanager.getplugin("terminalreporter")
    if reporter is not None and reporter.stats.get("skipped") and exitstatus == 0:
        session.exitstatus = 1


@pytest.fixture(scope="module")
def spark():
    try:
        from pyspark.sql import SparkSession
    except ImportError:
        if os.environ.get("REQUIRE_SPARK") == "1":
            pytest.fail("PySpark missing")
        pytest.skip("PySpark not installed")
    session = (SparkSession.builder.master("local[2]").appName("accelerator-tests")
               .config("spark.ui.enabled", "false").config("spark.sql.session.timeZone", "UTC")
               .config("spark.sql.shuffle.partitions", "2").getOrCreate())
    yield session
    session.stop()
