
import pytest

from python.cloud.runner import load_config, run_pipeline


def test_load_config():
    config = load_config(
        "python/cloud/config/customer_activity.json"
    )

    assert config["job_name"] == "customer_activity_flatten"
    assert config["output_format"] == "parquet"


def test_invalid_job():
    config = {
        "job_name": "invalid_job",
        "input_path": "data/raw/customer_activity.jsonl",
        "output_path": "data/processed/test",
        "output_format": "parquet",
        "write_mode": "overwrite"
    }

    with pytest.raises(ValueError, match="Unknown job"):
        run_pipeline(config)
