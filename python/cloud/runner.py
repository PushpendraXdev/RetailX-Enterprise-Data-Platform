
import argparse
import json
import os

from pyspark.sql import SparkSession

from python.cloud.transformations.flatten_customer_activity import (
    flatten_customer_activity
)


def load_config(config_path):
    with open(config_path, "r", encoding="utf-8") as file:
        return json.load(file)


def run_pipeline(config):
    base_dir = os.path.dirname(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    )

    input_path = os.path.join(base_dir, config["input_path"])
    output_path = os.path.join(base_dir, config["output_path"])

    transformations = {
        "customer_activity_flatten": flatten_customer_activity
    }

    job_name = config["job_name"]

    if job_name not in transformations:
        raise ValueError(f"Unknown job: {job_name}")

    spark = (
        SparkSession.builder
        .master("local[*]")
        .appName(job_name)
        .getOrCreate()
    )

    try:
        df = transformations[job_name](spark, input_path)

        print("Job:", job_name)
        print("Total records:", df.count())

        (
            df.write
            .format(config["output_format"])
            .mode(config["write_mode"])
            .save(output_path)
        )

        print("Pipeline completed successfully.")
        print("Output:", output_path)

    finally:
        spark.stop()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)

    args = parser.parse_args()

    config = load_config(args.config)
    run_pipeline(config)
