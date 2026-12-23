
import os
from pyspark.sql import SparkSession

from python.cloud.transformations.flatten_customer_activity import (
    flatten_customer_activity
)

# Project root directory
BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

# Input and output paths
INPUT_PATH = os.path.join(
    BASE_DIR,
    "data",
    "raw",
    "customer_activity.jsonl"
)

OUTPUT_PATH = os.path.join(
    BASE_DIR,
    "data",
    "processed",
    "customer_activity"
)

# Create Spark session
spark = (
    SparkSession.builder
    .master("local[*]")
    .appName("RetailX-Customer-Activity")
    .getOrCreate()
)

try:
    # Flatten nested JSON
    df = flatten_customer_activity(spark, INPUT_PATH)

    # Display record count and sample
    print("Total records:", df.count())
    df.show(5, truncate=False)

    # Save flattened data in Parquet format
    df.write.mode("overwrite").parquet(OUTPUT_PATH)

    print("Flattened data saved successfully.")
    print("Output location:", OUTPUT_PATH)

finally:
    spark.stop()
