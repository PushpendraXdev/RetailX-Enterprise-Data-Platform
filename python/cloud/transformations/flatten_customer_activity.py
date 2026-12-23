from pyspark.sql import DataFrame, SparkSession
from pyspark.sql.functions import col
from pyspark.sql.types import StructType, StructField, StringType


def flatten_customer_activity(
    spark: SparkSession,
    input_path: str
) -> DataFrame:

    schema = StructType([
        StructField("event_id", StringType(), True),
        StructField("event_ts", StringType(), True),
        StructField("customer_id", StringType(), True),
        StructField("event_type", StringType(), True),
        StructField("device", StructType([
            StructField("type", StringType(), True),
            StructField("os", StringType(), True)
        ]), True),
        StructField("context", StructType([
            StructField("campaign", StringType(), True),
            StructField("source", StringType(), True)
        ]), True)
    ])

    df = spark.read.schema(schema).json(input_path)

    return df.select(
        "event_id",
        "event_ts",
        "customer_id",
        "event_type",
        col("device.type").alias("device_type"),
        col("device.os").alias("device_os"),
        col("context.campaign").alias("campaign"),
        col("context.source").alias("source")
    )