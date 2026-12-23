import os
import pytest
from pyspark.sql import SparkSession

from python.cloud.transformations.flatten_customer_activity import (
    flatten_customer_activity
)


@pytest.fixture(scope="module")
def spark():
    session = (
        SparkSession.builder
        .master("local[1]")
        .appName("RetailX-Unit-Test")
        .getOrCreate()
    )
    yield session
    session.stop()


def test_flatten_customer_activity(spark, tmp_path):
    input_file = tmp_path / "customer_activity.jsonl"

    input_file.write_text(
        '{"event_id":"EV001","event_ts":"2026-10-16 10:00:00",'
        '"customer_id":"C001","event_type":"view",'
        '"device":{"type":"mobile","os":"Android"},'
        '"context":{"campaign":"Diwali","source":"app"}}\n',
        encoding="utf-8"
    )

    result = flatten_customer_activity(spark, str(input_file))

    assert result.count() == 1
    assert "device_type" in result.columns
    assert "device_os" in result.columns
    assert result.first()["device_type"] == "mobile"
    assert result.first()["campaign"] == "Diwali"