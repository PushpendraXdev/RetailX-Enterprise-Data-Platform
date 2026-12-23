# Source-to-Target Mapping

| Source | Target | Purpose |
|---|---|---|
| sales CSV files | RAW_SALES | Immutable sales ingestion |
| customers.csv | RAW_CUSTOMERS | Customer master |
| products.csv | RAW_PRODUCTS | Product master |
| stores.csv | RAW_STORES | Store master |
| suppliers.csv | RAW_SUPPLIERS | Supplier master |
| products_update_20261016.csv | Product staging/history | Product changes |
| inventory_movements.csv | RAW_INVENTORY_MOVEMENTS | Inventory events |
| customer_activity.jsonl | Curated activity dataset | Customer event analytics |

## Processing Flow
Raw sources -> Typed staging -> Validation -> Accepted/Rejected records -> Dimensions and Fact tables -> Analytics.

Oracle SQL/PLSQL handles relational ingestion, validation and warehouse processing. Python/Pandas handles profiling and orchestration. PySpark handles nested JSON transformation. AWS provides cloud storage and processing.
