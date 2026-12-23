
import csv
import hashlib
import getpass
import json
from pathlib import Path

import oracledb


ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw"
BATCH_SIZE = 1000

TABLES = {
    "customers.csv": ("RAW_CUSTOMERS", [
        "CUSTOMER_ID", "CUSTOMER_NAME", "CITY",
        "SEGMENT", "SIGNUP_DATE", "EMAIL"
    ]),
    "products.csv": ("RAW_PRODUCTS", [
        "PRODUCT_ID", "PRODUCT_NAME", "CATEGORY",
        "UNIT_COST", "LIST_PRICE", "SUPPLIER_ID"
    ]),
    "products_update_20261016.csv": ("RAW_PRODUCT_UPDATES", [
        "PRODUCT_ID", "PRODUCT_NAME", "CATEGORY",
        "UNIT_COST", "LIST_PRICE", "SUPPLIER_ID",
        "EFFECTIVE_FROM"
    ]),
    "stores.csv": ("RAW_STORES", [
        "STORE_ID", "STORE_NAME", "CITY", "REGION", "OPEN_DATE"
    ]),
    "suppliers.csv": ("RAW_SUPPLIERS", [
        "SUPPLIER_ID", "SUPPLIER_NAME", "SUPPLIER_CITY", "RISK_TIER"
    ]),
    "inventory_movements.csv": ("RAW_INVENTORY_MOVEMENTS", [
        "MOVEMENT_ID", "MOVEMENT_TS", "STORE_ID", "PRODUCT_ID",
        "MOVEMENT_TYPE", "QUANTITY_DELTA", "REFERENCE_ID"
    ]),
}

SALES_COLUMNS = [
    "TRANSACTION_ID", "TRANSACTION_TS", "STORE_ID",
    "CUSTOMER_ID", "PRODUCT_ID", "QUANTITY", "UNIT_PRICE",
    "DISCOUNT_PCT", "PAYMENT_METHOD", "CHANNEL",
    "GROSS_AMOUNT", "NET_AMOUNT"
]


def get_mapping(filename):
    if filename.startswith("sales_") and filename.endswith(".csv"):
        return "RAW_SALES", SALES_COLUMNS

    return TABLES.get(filename)


def file_hash(path):
    digest = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


def load_file(connection, path):
    mapping = get_mapping(path.name)

    if mapping is None:
        raise ValueError(f"No table mapping for {path.name}")

    table, columns = mapping
    digest = file_hash(path)
    batch_id = digest[:32]

    cursor = connection.cursor()

    cursor.execute("""
        SELECT AUDIT_ID, STATUS
        FROM ETL_FILE_AUDIT
        WHERE FILE_HASH = :hash
    """, {"hash": digest})

    existing = cursor.fetchone()

    if existing and existing[1] == "SUCCESS":
        print(f"SKIPPED: {path.name} (already loaded)")
        cursor.close()
        return

    if existing:
        audit_id = existing[0]
        cursor.execute("""
            UPDATE ETL_FILE_AUDIT
            SET STATUS = 'PROCESSING',
                STARTED_AT = SYSTIMESTAMP,
                COMPLETED_AT = NULL,
                ERROR_MESSAGE = NULL,
                INSERTED_ROW_COUNT = 0
            WHERE AUDIT_ID = :id
        """, {"id": audit_id})
    else:
        cursor.execute("""
            INSERT INTO ETL_FILE_AUDIT
                (BATCH_ID, SOURCE_FILE, FILE_HASH, STATUS)
            VALUES (:batch, :filename, :hash, 'PROCESSING')
        """, {
            "batch": batch_id,
            "filename": path.name,
            "hash": digest
        })

        cursor.execute("""
            SELECT AUDIT_ID
            FROM ETL_FILE_AUDIT
            WHERE FILE_HASH = :hash
        """, {"hash": digest})

        audit_id = cursor.fetchone()[0]

    connection.commit()

    metadata_columns = [
        "BATCH_ID", "SOURCE_FILE", "SOURCE_ROW_NUMBER"
    ]

    insert_columns = metadata_columns + columns + ["RAW_PAYLOAD"]

    placeholders = ", ".join(
        f":{i}" for i in range(1, len(insert_columns) + 1)
    )

    sql = f"""
        INSERT INTO {table} ({", ".join(insert_columns)})
        VALUES ({placeholders})
    """

    source_count = 0
    inserted_count = 0
    batch = []

    try:
        with path.open(
            "r", encoding="utf-8-sig", newline=""
        ) as file:
            reader = csv.DictReader(file)

            if reader.fieldnames != [
                c.lower() for c in columns
            ]:
                raise ValueError(
                    f"Unexpected headers in {path.name}: "
                    f"{reader.fieldnames}"
                )

            for row_number, row in enumerate(reader, start=2):
                source_count += 1

                values = [
                    batch_id,
                    path.name,
                    row_number
                ]

                values.extend(row[col.lower()] for col in columns)

                payload = json.dumps(row, ensure_ascii=False)
                values.append(payload)

                batch.append(tuple(values))

                if len(batch) >= BATCH_SIZE:
                    cursor.executemany(sql, batch)
                    inserted_count += len(batch)
                    batch.clear()

            if batch:
                cursor.executemany(sql, batch)
                inserted_count += len(batch)

        cursor.execute("""
            UPDATE ETL_FILE_AUDIT
            SET STATUS = 'SUCCESS',
                SOURCE_ROW_COUNT = :source_count,
                INSERTED_ROW_COUNT = :inserted_count,
                COMPLETED_AT = SYSTIMESTAMP
            WHERE AUDIT_ID = :audit_id
        """, {
            "source_count": source_count,
            "inserted_count": inserted_count,
            "audit_id": audit_id
        })

        connection.commit()
        print(
            f"SUCCESS: {path.name} | "
            f"Rows: {inserted_count}"
        )

    except Exception as error:
        connection.rollback()

        cursor.execute("""
            UPDATE ETL_FILE_AUDIT
            SET STATUS = 'FAILED',
                SOURCE_ROW_COUNT = :source_count,
                INSERTED_ROW_COUNT = 0,
                COMPLETED_AT = SYSTIMESTAMP,
                ERROR_MESSAGE = :error
            WHERE AUDIT_ID = :audit_id
        """, {
            "source_count": source_count,
            "error": str(error)[:3900],
            "audit_id": audit_id
        })

        connection.commit()
        print(f"FAILED: {path.name} | {error}")

    finally:
        cursor.close()


def main():
    username = input("Oracle username [SYSTEM]: ").strip() or "SYSTEM"
    password = getpass.getpass("Oracle password: ")

    connection = oracledb.connect(
        user=username,
        password=password,
        dsn="localhost:1521/freepdb1"
    )

    try:
        files = sorted(RAW_DIR.glob("*.csv"))

        print(f"\nCSV files discovered: {len(files)}")

        for path in files:
            load_file(connection, path)

        print("\nCSV ingestion process completed.")

    finally:
        connection.close()


if __name__ == "__main__":
    main()
