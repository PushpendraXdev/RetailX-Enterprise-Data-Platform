import boto3
import logging
import urllib.parse

logger = logging.getLogger()
logger.setLevel(logging.INFO)

glue = boto3.client("glue")

CRAWLER_NAME = "retailx-customer-activity-crawler"
EXPECTED_BUCKET = "retailx-data-278626223869"
EXPECTED_PREFIX = "staging/customer_activity/"

def lambda_handler(event, context):
    for record in event.get("Records", []):
        bucket = record["s3"]["bucket"]["name"]
        key = urllib.parse.unquote_plus(
            record["s3"]["object"]["key"]
        )

        if bucket != EXPECTED_BUCKET:
            continue

        if not key.startswith(EXPECTED_PREFIX):
            continue

        if not key.endswith(".parquet"):
            continue

        logger.info("New Parquet file detected: %s", key)

        try:
            glue.start_crawler(Name=CRAWLER_NAME)
            logger.info("Glue crawler started successfully")

        except glue.exceptions.CrawlerRunningException:
            logger.info("Glue crawler is already running")

    return {
        "statusCode": 200,
        "body": "S3 event processed"
    }