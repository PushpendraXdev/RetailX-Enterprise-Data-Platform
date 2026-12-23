
import json
from pathlib import Path

import pandas as pd


# Project paths
ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw"
OUTPUT_DIR = ROOT / "reports" / "profiling"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

inventory = []
column_profiles = []
schema_profiles = []
errors = []


def profile_file(file_path):
    file_name = file_path.name
    file_size = file_path.stat().st_size

    try:
        # Read CSV or JSONL
        if file_path.suffix.lower() == ".csv":
            df = pd.read_csv(
                file_path,
                encoding="utf-8-sig",
                low_memory=False
            )
            file_type = "CSV"

        elif file_path.suffix.lower() == ".jsonl":
            df = pd.read_json(file_path, lines=True)
            file_type = "JSONL"

        else:
            return

        row_count = len(df)
        column_count = len(df.columns)

        # Handle nested JSON dictionaries during duplicate detection
        if file_type == "JSONL":
            duplicate_count = int(
                df.astype(str).duplicated().sum()
            )
        else:
            duplicate_count = int(df.duplicated().sum())

        # File-level inventory
        inventory.append({
            "file_name": file_name,
            "file_type": file_type,
            "file_size_bytes": file_size,
            "row_count": row_count,
            "column_count": column_count,
            "duplicate_rows": duplicate_count,
            "status": "SUCCESS"
        })

        # Column-level profiling
        for column in df.columns:
            null_count = int(df[column].isna().sum())

            column_profiles.append({
                "file_name": file_name,
                "column_name": column,
                "inferred_dtype": str(df[column].dtype),
                "null_count": null_count,
                "non_null_count": row_count - null_count,
                "null_percentage": round(
                    (null_count / row_count) * 100, 2
                ) if row_count else 0
            })

        # Schema information
        schema_profiles.append({
            "file_name": file_name,
            "columns": list(df.columns),
            "data_types": {
                col: str(dtype)
                for col, dtype in df.dtypes.items()
            }
        })

        print(
            f"[SUCCESS] {file_name} | "
            f"Rows: {row_count} | "
            f"Columns: {column_count} | "
            f"Duplicates: {duplicate_count}"
        )

    except Exception as error:
        errors.append({
            "file_name": file_name,
            "error": str(error)
        })

        inventory.append({
            "file_name": file_name,
            "file_type": file_path.suffix.lower(),
            "file_size_bytes": file_size,
            "row_count": None,
            "column_count": None,
            "duplicate_rows": None,
            "status": "FAILED"
        })

        print(f"[ERROR] {file_name}: {error}")


def main():
    if not RAW_DIR.exists():
        print(f"Raw directory not found: {RAW_DIR}")
        return

    files = sorted(
        file for file in RAW_DIR.iterdir()
        if file.suffix.lower() in [".csv", ".jsonl"]
    )

    print(f"\nFound {len(files)} source files.\n")

    for file_path in files:
        profile_file(file_path)

    # Save reports
    pd.DataFrame(inventory).to_csv(
        OUTPUT_DIR / "source_inventory.csv", index=False
    )

    pd.DataFrame(column_profiles).to_csv(
        OUTPUT_DIR / "column_profile.csv", index=False
    )

    with open(
        OUTPUT_DIR / "schema_profile.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(schema_profiles, file, indent=4, default=str)

    pd.DataFrame(errors).to_csv(
        OUTPUT_DIR / "profiling_errors.csv", index=False
    )

    print("\n========== PROFILING SUMMARY ==========")
    print(f"Total files: {len(files)}")
    print(f"Successful: {len(inventory) - len(errors)}")
    print(f"Failed: {len(errors)}")
    print(f"Reports saved in: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
