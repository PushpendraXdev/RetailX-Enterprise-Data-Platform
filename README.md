# RetailX – Enterprise Data Engineering Platform

## 1. Project Overview

RetailX is an enterprise data engineering project designed to build an end-to-end retail data processing and analytics platform.

The platform processes multiple retail datasets, performs data profiling and validation, builds a dimensional data warehouse, applies PySpark transformations and integrates AWS cloud services for storage, cataloguing and analytical querying.

The project uses Oracle SQL/PLSQL, Python, Pandas, PySpark and AWS technologies.

## 2. Technology Stack

| Category | Technology |
|---|---|
| Database | Oracle SQL / PL-SQL |
| Programming | Python |
| Data Profiling | Pandas |
| Big Data Processing | PySpark |
| Cloud Storage | Amazon S3 |
| Data Catalog | AWS Glue |
| Analytics | Amazon Athena |
| Version Control | Git and GitHub |

## 3. Project Architecture

```text
                 SOURCE DATA
                      |
                      v
                 RAW DATA
                      |
                      v
             PYTHON / PANDAS
                PROFILING
                      |
                      v
              ORACLE INGESTION
                      |
                      v
            STAGING AND VALIDATION
                      |
             +--------+--------+
             |        |        |
             v        v        v
          ACCEPTED  REJECTED  DUPLICATES
             |
             v
       DATA WAREHOUSE
       STAR SCHEMA
             |
             v
       SQL ANALYTICS
             |
             v
       BUSINESS RESULTS


       CUSTOMER ACTIVITY JSONL
                 |
                 v
              PYSPARK
                 |
                 v
          NESTED JSON FLATTENING
                 |
                 v
           PARQUET DATASET
                 |
                 v
             AMAZON S3
                 |
                 v
          AWS GLUE CATALOG
                 |
                 v
             ATHENA
```

## 4. Source Data Inventory

The project contains 38 source files.

| Source | Records |
|---|---:|
| Customers | 12,000 |
| Products | 1,200 |
| Stores | 30 |
| Suppliers | 250 |
| Inventory Movements | 50,000 |
| Customer Activity JSONL | 20,000 |
| Product Updates | 180 |
| Sales CSV Files | 300,500 |

## 5. Project Results – WP1 to WP4

### WP1–WP2: Data Investigation, Oracle Ingestion and Validation

#### Data Quality and Reconciliation

| Metric | Records |
|---|---:|
| Raw sales records | 300,500 |
| Valid sales records | 299,054 |
| Rejected records | 946 |
| Duplicate records quarantined | 500 |
| Final fact sales records | 299,054 |

**Reconciliation:**

`300,500 = 299,054 + 946 + 500`

All raw sales records were accounted for across valid, rejected and duplicate records.

Identified data quality issues:

- Exact duplicate sales records.
- Invalid transaction dates.
- Missing customer IDs.
- Duplicate transaction IDs.
- Invalid quantity values.
- Invalid unit prices.
- Invalid discount values.
- Gross amount mismatches.
- Net amount mismatches.
- Unknown product IDs.

### WP3: Data Warehouse

| Table | Records |
|---|---:|
| DIM_CUSTOMER | 12,001 |
| DIM_PRODUCT | 1,381 |
| DIM_STORE | 31 |
| DIM_SUPPLIER | 251 |
| DIM_DATE | 30 |
| DIM_CHANNEL | 25 |
| FACT_SALES | 299,054 |

Implementation results:

- Implemented SCD Type 2 for product history.
- Loaded 249 sales records using the unknown customer dimension member.
- No unknown product, store or channel mappings in the fact table.
- Implemented a dimensional star schema.

### WP4: Business Analytics

| Metric | Result |
|---|---:|
| Gross Revenue | 2,266,035,632.78 |
| Net Revenue | 2,141,343,998.49 |
| SQL Analytics Queries Executed | 10 |

#### Performance Tuning

- Evaluated the execution plan for city-wise monthly revenue.
- Observed a full table scan on `FACT_SALES` with a hash join and group-by operation.
- Tested a composite index on `(DATE_KEY, STORE_KEY)`.
- The optimizer retained the original execution plan, with no estimated cost improvement.
- Removed the unused test index.

## 6. Team Contributions and Workstream Responsibilities

### Member 1 – Database Workstream

**WP1–WP4 | Layer 1 to Layer 6**

Responsibilities and implementation:

- Source data investigation.
- Python and Pandas profiling.
- Oracle RAW ingestion.
- STAGING and REJECT processing.
- PL/SQL validation packages.
- Data warehouse development.
- Star schema implementation.
- SCD Type 2.
- Data reconciliation.
- All 10 advanced SQL queries.
- SQL execution plan analysis and performance tuning.

### Member 2 – Cloud Workstream

**WP5–WP7 | Layer 7 to Layer 9**

Responsibilities:

- Python engineering and parameterized runner integration.
- PySpark transformations.
- Nested JSON flattening.
- Unit tests.
- AWS S3 integration.
- AWS Glue Data Catalog.
- Amazon Athena.
- Lambda / Step Functions automation.
- CloudWatch monitoring.
- Reliability and incident recovery.

#### Member 2 – Implemented Results

**Completed and verified:**

- Developed a parameterized Python pipeline runner.
- Implemented nested JSON flattening using PySpark.
- Processed 20,000 customer activity records.
- Generated an 8-column Parquet dataset.
- Created unit tests for transformation and runner.
- Uploaded Parquet output to Amazon S3.
- Configured AWS Glue crawler and Data Catalog.
- Executed analytical queries using Amazon Athena.
- Verified 20,000 records in the Athena table.

**Pending implementation and validation:**

- Lambda or Step Functions automated workflow.
- CloudWatch workflow monitoring.
- Reliability incident simulation and recovery validation.
- Additional validation-rule test coverage.

## 7. WP5–WP7: Python, PySpark and AWS Cloud Processing

### Python Engineering

- Created a parameterized Python runner.
- Integrated JSON-based job configuration.
- Implemented configurable input and output paths.
- Added output format and write-mode configuration.
- Created automated unit tests.

### PySpark Transformations

Input:

`data/raw/customer_activity.jsonl`

Processing:

- Read nested customer activity JSON records.
- Flattened nested device and context fields.
- Generated a structured dataset.

Output columns:

1. event_id
2. event_ts
3. customer_id
4. event_type
5. device_type
6. device_os
7. campaign
8. source

Processing result:

| Metric | Result |
|---|---:|
| Input Records | 20,000 |
| Output Columns | 8 |
| Output Format | Parquet |

### AWS Integration

**Amazon S3**

Transformed Parquet output:

`s3://retailx-data-278626223869/staging/customer_activity/`

**AWS Glue**

- Crawler: `retailx-customer-activity-crawler`
- Database: `retailx_data_catalog`
- Table: `customer_activity`

**Amazon Athena**

Executed analytical queries on the Glue Catalog table.

Example:

```sql
SELECT event_type, COUNT(*) AS total_events
FROM customer_activity
GROUP BY event_type
ORDER BY total_events DESC;
```

Verified total records: 20,000.

## 8. Local Execution Instructions

### Activate Virtual Environment

```cmd
.venv\Scripts\activate
```

### Install Dependencies

```cmd
pip install -r requirements.txt
```

### Run PySpark Transformation

```cmd
python python/cloud/run_flatten.py
```

### Run Parameterized Pipeline

```cmd
python python/cloud/runner.py --config python/cloud/config/customer_activity.json
```

### Execute Unit Tests

```cmd
pytest python/cloud/tests -v
```

## 9. Documentation Structure

| File / Folder | Description |
|---|---|
| `docs/data_inventory.md` | Source data inventory |
| `docs/data_quality_report.md` | Data quality findings |
| `docs/business_rules.md` | Business validation rules |
| `docs/source_to_target_mapping.md` | Source-to-target mapping |
| `reports/profiling/` | Data profiling results |
| `python/cloud/` | Cloud processing implementation |

## 10. End-to-End Project Workflow

1. Source data investigation and inventory.
2. Python and Pandas data profiling.
3. Oracle RAW data ingestion.
4. Staging and data validation.
5. Accepted, rejected and duplicate record classification.
6. Dimensional data warehouse development.
7. Star schema and SCD Type 2 implementation.
8. Source-to-target reconciliation.
9. Advanced SQL analytics and performance tuning.
10. Python parameterized pipeline development.
11. PySpark nested JSON transformation.
12. Parquet dataset generation.
13. Amazon S3 integration.
14. AWS Glue Data Catalog registration.
15. Amazon Athena analytical querying.

## 11. Future Enhancements

The following components are planned but are not yet verified as implemented:

- AWS Lambda or Step Functions-based automated processing.
- CloudWatch monitoring and error tracking.
- Automated incident detection and recovery.
- Additional validation-rule testing.
- End-to-end cloud workflow automation.

## 12. Important Notes

- Raw source data must remain immutable.
- Pipeline processing should be rerunnable and idempotent.
- Credentials and sensitive configuration must not be committed to Git.
- Reconciliation and validation results should be supported by execution evidence.
- Only implemented and tested features are reported as completed.

## 13. Repository

GitHub Repository:

https://github.com/PushpendraXdev/RetailX-Enterprise-Data-Platform

