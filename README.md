## Project Results

### WP1–WP4: Data Investigation, Oracle Warehouse & SQL Analytics

#### Data Quality and Reconciliation

| Metric | Records |
|---|---:|
| Raw sales records | 300,500 |
| Valid sales records | 299,054 |
| Rejected records | 946 |
| Duplicate records quarantined | 500 |
| Final fact sales records | 299,054 |

**Reconciliation:** 300,500 = 299,054 + 946 + 500

All raw sales records were accounted for across valid, rejected and duplicate records.

#### Data Warehouse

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

#### Business Analytics

| Metric | Result |
|---|---:|
| Gross revenue | 2,266,035,632.78 |
| Net revenue | 2,141,343,998.49 |
| SQL analytics queries executed | 10 |

#### Performance Tuning

- Evaluated the execution plan for city-wise monthly revenue.
- Observed a full table scan on `FACT_SALES` with a hash join and group-by operation.
- Tested a composite index on `(DATE_KEY, STORE_KEY)`.
- The optimizer retained the original execution plan, with no estimated cost improvement.
- Removed the unused test index.
