import pytest


@pytest.fixture(scope="session")
def spark():
    """A small local Spark session, so silver steps can be tested without Databricks."""
    pyspark = pytest.importorskip("pyspark.sql")
    session = pyspark.SparkSession.builder.master("local[1]").appName("tests").getOrCreate()
    yield session
    session.stop()
