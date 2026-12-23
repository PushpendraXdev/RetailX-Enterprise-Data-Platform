# RetailX – Enterprise Data Engineering Platform

## Project Results – WP1 to WP4

### WP1–WP2: Data Investigation, Quality and Reconciliation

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

- Implemented SCD Type 2 for product history.
- Loaded 249 sales records using the unknown customer dimension member.
- No unknown product, store or channel mappings in the fact table.

### WP4: Business Analytics

| Metric | Result |
|---|---:|
| Gross Revenue | 2,266,035,632.78 |
| Net Revenue | 2,141,343,998.49 |
| SQL Analytics Queries Executed | 10 |

### Performance Tuning

- Evaluated the execution plan for city-wise monthly revenue.
- Observed a full table scan on `FACT_SALES` with a hash join and group-by operation.
- Tested a composite index on `(DATE_KEY, STORE_KEY)`.
- The optimizer retained the original execution plan, with no estimated cost improvement.
- Removed the unused test index.

---

## 1. Project Overview

RetailX is an enterprise data engineering project designed to process retail data from multiple sources, validate data quality, build a structured data warehouse, and enable analytical reporting.

The platform integrates Oracle SQL/PLSQL, Python, Pandas, PySpark and AWS services to implement a data engineering workflow.

## 2. Technology Stack

- **Database:** Oracle SQL / PL-SQL
- **Programming:** Python
- **Data Profiling:** Pandas
- **Big Data Processing:** PySpark
- **Cloud Storage:** Amazon S3
- **Metadata Catalog:** AWS Glue Data Catalog
- **Query Engine:** Amazon Athena
- **Version Control:** Git and GitHub

## 3. Project Architecture

```text
Source Data
    |
    v
Raw Data Layer
    |
    v
Data Profiling (Python / Pandas)
    |
    v
Oracle Staging and Validation
    |
    v
Accepted / Rejected / Duplicate Quarantine
    |
    v
Data Warehouse
(Fact and Dimension Tables)
    |
    v
SQL Analytics and Reporting

Customer Activity JSONL
    |
    v
PySpark Transformation
    |
    v
Flattened Parquet Dataset
    |
    v
Amazon S3
    |
    v
AWS Glue Data Catalog
    |
    v
Amazon Athena
```

## 4. Source Data

The project contains 38 source files.

| Source | Records |
|---|---:|
| Customers | 12,000 |
| Products | 1,200 |
| Stores | 30 |
| Suppliers | 250 |
| Inventory Movements | 50,000 |
| Customer Activity | 20,000 |
| Product Updates | 180 |
| Sales CSV Files | 300,500 |

## 5. Data Quality

Identified data quality issues include:

- Exact duplicate sales records.
- Invalid transaction dates.
- Missing customer IDs.
- Duplicate transaction IDs.
- Invalid quantities and prices.
- Invalid discounts.
- Gross and net amount mismatches.
- Unknown product references.

Invalid records are validated during staging and handled through rejection or quarantine processes with reason codes.

Raw source data must remain immutable.

See `docs/data_quality_report.md` for details.

## 6. Business Rules

- Source data must remain unchanged.
- Every source record must be accounted for.
- Transaction dates must be valid.
- Quantity must be positive.
- Prices must be non-negative.
- Customer, product and store references must be validated.
- Revenue calculations must reconcile.
- Product history must preserve changes through SCD Type 2.
- Pipeline execution should be rerunnable and idempotent.

See `docs/business_rules.md`.

## 7. Source-to-Target Mapping

| Source | Target | Purpose |
|---|---|---|
| Sales CSV files | RAW_SALES | Immutable sales ingestion |
| customers.csv | RAW_CUSTOMERS | Customer master |
| products.csv | RAW_PRODUCTS | Product master |
| stores.csv | RAW_STORES | Store master |
| suppliers.csv | RAW_SUPPLIERS | Supplier master |
| products_update_20261016.csv | Product staging/history | Product changes |
| inventory_movements.csv | RAW_INVENTORY_MOVEMENTS | Inventory events |
| customer_activity.jsonl | Curated activity dataset | Customer event analytics |

Processing flow:

`Raw Sources → Typed Staging → Validation → Accepted/Rejected Records → Dimensions and Fact Tables → Analytics`

Oracle SQL/PLSQL handles relational ingestion, validation and warehouse processing. Python/Pandas handles profiling and orchestration. PySpark handles nested JSON transformation. AWS provides cloud storage, cataloguing and querying.

## 8. Member 2 – Cloud Workstream

Implemented components:

- PySpark nested JSON flattening.
- Parameterized Python pipeline runner.
- JSON-based job configuration.
- Unit tests for transformation and runner.
- Local Parquet generation.
- Amazon S3 staging upload.
- AWS Glue crawler and Data Catalog integration.
- Athena analytical queries.

### Customer Activity Processing

| Component | Details |
|---|---|
| Input | `data/raw/customer_activity.jsonl` |
| Input records | 20,000 |
| Output | Flattened Parquet dataset |
| Output columns | 8 |
| Glue database | `retailx_data_catalog` |
| Athena table | `customer_activity` |

## 9. Local Execution

Activate the virtual environment:

```cmd
.venv\Scripts\activate
```

Install dependencies if required:

```cmd
pip install -r requirements.txt
```

Run the PySpark transformation:

```cmd
python python/cloud/run_flatten.py
```

Run the parameterized pipeline:

```cmd
python python/cloud/runner.py --config python/cloud/config/customer_activity.json
```

Run unit tests:

```cmd
pytest python/cloud/tests -v
```

## 10. AWS Cloud Processing

### Amazon S3

Transformed Parquet dataset location:

```text
s3://retailx-data-278626223869/staging/customer_activity/
```

### AWS Glue

Crawler:

```text
retailx-customer-activity-crawler
```

Glue database:

```text
retailx_data_catalog
```

### Amazon Athena

Table:

```text
customer_activity
```

Example analytical query:

```sql
SELECT event_type, COUNT(*) AS total_events
FROM customer_activity
GROUP BY event_type
ORDER BY total_events DESC;
```

### Future Enhancement

AWS Lambda or Step Functions-based automated triggering and CloudWatch workflow monitoring are planned enhancements and are not part of the currently implemented cloud workflow.

## 11. Documentation

- `docs/data_inventory.md` – Source file inventory.
- `docs/data_quality_report.md` – Identified data quality issues.
- `docs/business_rules.md` – Business validation rules.
- `docs/source_to_target_mapping.md` – Source-to-target mapping.
- `reports/profiling/` – Data profiling results.

## 12. Team Contributions

The project is divided into workstreams covering:

- Source investigation and data profiling.
- Oracle ingestion and validation.
- Data warehouse development.
- SQL analytics and performance tuning.
- Python and PySpark engineering.
- AWS cloud integration.

**Member 2 contribution:** Cloud processing pipeline, nested JSON flattening, parameterized runner, testing, S3 integration, Glue Data Catalog and Athena validation.
