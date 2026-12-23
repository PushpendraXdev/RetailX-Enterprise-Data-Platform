# RetailX-Enterprise-Data-Platform



\# RetailX – Enterprise Data Engineering Platform



\## 1. Project Overview



RetailX is an enterprise data engineering project designed to process retail data from multiple sources, validate data quality, build a structured data warehouse, and enable analytical reporting.



The platform integrates Oracle SQL/PLSQL, Python, Pandas, PySpark and AWS services to implement a scalable data engineering workflow.



\## 2. Technology Stack



\- \*\*Database:\*\* Oracle SQL / PL-SQL

\- \*\*Programming:\*\* Python

\- \*\*Data Profiling:\*\* Pandas

\- \*\*Big Data Processing:\*\* PySpark

\- \*\*Cloud Storage:\*\* Amazon S3

\- \*\*Metadata Catalog:\*\* AWS Glue Data Catalog

\- \*\*Query Engine:\*\* Amazon Athena

\- \*\*Version Control:\*\* Git and GitHub



\## 3. Project Architecture



```text

Source Data

&#x20;   |

&#x20;   v

Raw Data Layer

&#x20;   |

&#x20;   v

Data Profiling (Python / Pandas)

&#x20;   |

&#x20;   v

Oracle Staging and Validation

&#x20;   |

&#x20;   v

Accepted / Rejected / Duplicate Quarantine

&#x20;   |

&#x20;   v

Data Warehouse

(Fact and Dimension Tables)

&#x20;   |

&#x20;   v

SQL Analytics and Reporting



Customer Activity JSONL

&#x20;   |

&#x20;   v

PySpark Transformation

&#x20;   |

&#x20;   v

Flattened Parquet Dataset

&#x20;   |

&#x20;   v

Amazon S3

&#x20;   |

&#x20;   v

AWS Glue Data Catalog

&#x20;   |

&#x20;   v

Amazon Athena

```



\## 4. Source Data



The project contains 38 source files:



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



\## 5. Data Quality



Identified data quality issues include:



\- Exact duplicate sales records.

\- Invalid transaction dates.

\- Missing customer IDs.

\- Duplicate transaction IDs.

\- Invalid quantities and prices.

\- Invalid discounts.

\- Gross and net amount mismatches.

\- Unknown product references.



Invalid records are intended to be quarantined with appropriate reason codes. Raw source data must remain immutable.



See `docs/data\_quality\_report.md` for details.



\## 6. Business Rules



\- Source data must remain unchanged.

\- Every source record must be accounted for.

\- Transaction dates must be valid.

\- Quantity must be positive.

\- Prices must be non-negative.

\- Customer, product and store references must be validated.

\- Revenue calculations must reconcile.

\- Product history must preserve changes through SCD Type 2.

\- Pipeline execution should be rerunnable and idempotent.



See `docs/business\_rules.md`.



\## 7. Member 2 – Cloud Workstream



Implemented components:



\- PySpark nested JSON flattening.

\- Parameterized Python pipeline runner.

\- JSON-based job configuration.

\- Unit tests for transformation and runner.

\- Local Parquet generation.

\- Amazon S3 staging upload.

\- AWS Glue crawler and Data Catalog integration.

\- Athena analytical queries.



Customer activity processing:

\- Input: `data/raw/customer\_activity.jsonl`

\- Input records: 20,000

\- Output: Flattened Parquet dataset

\- Output columns: 8

\- Catalog table: `customer\_activity`

\- AWS Glue database: `retailx\_data\_catalog`



\## 8. Local Execution



Activate the virtual environment:



```cmd

.venv\\Scripts\\activate

```



Install dependencies if required:



```cmd

pip install -r requirements.txt

```



Run the PySpark transformation:



```cmd

python python/cloud/run\_flatten.py

```



Run the parameterized pipeline:



```cmd

python python/cloud/runner.py --config python/cloud/config/customer\_activity.json

```



Run unit tests:



```cmd

pytest python/cloud/tests -v

```



\## 9. AWS Processing



The transformed Parquet dataset is uploaded to:



```text

s3://retailx-data-278626223869/staging/customer\_activity/

```



AWS Glue crawler:



```text

retailx-customer-activity-crawler

```



Glue database:



```text

retailx\_data\_catalog

```



Athena table:



```text

customer\_activity

```



Example query:



```sql

SELECT event\_type, COUNT(\*) AS total\_events

FROM customer\_activity

GROUP BY event\_type

ORDER BY total\_events DESC;

```



\## 10. Documentation



\- `docs/data\_inventory.md` – Source file inventory.

\- `docs/data\_quality\_report.md` – Identified quality issues.

\- `docs/business\_rules.md` – Business validation rules.

\- `docs/source\_to\_target\_mapping.md` – Source-to-target mapping.

\- `reports/profiling/` – Data profiling results.



\## 11. Team Contributions



The project is divided into workstreams covering source investigation, Oracle ingestion, data warehousing, SQL analytics, Python/PySpark engineering and AWS cloud integration.



Member 2 contribution: Cloud processing pipeline, nested JSON flattening, parameterized runner, testing, S3 integration, Glue Catalog and Athena validation.



\## 12. Important Note



This README documents the implemented cloud workflow and the overall project design. Remaining challenge requirements should be validated against actual execution evidence before final submission.





