
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

CLEAN_DIR = BASE_DIR / "data" / "clean"
STAGING_DIR = BASE_DIR / "data" / "staging"
CORE_DIR = BASE_DIR / "data" / "core"

STAGING_DIR.mkdir(parents=True, exist_ok=True)
CORE_DIR.mkdir(parents=True, exist_ok=True)

PRIMARY_KEYS = {
    "patients": "patient_id",
    "doctors": "doctor_id",
    "appointments": "appointment_id",
    "prescriptions": "prescription_id",
    "billing": "bill_id",
    "payments": "payment_id",
    "departments": "department_id",
    "lab_tests": "test_id",
    "admissions": "admission_id",
    "staff": "staff_id"
}

def process_batch(batch_id):
    batch_folder = CLEAN_DIR / batch_id

    if not batch_folder.exists():
        raise FileNotFoundError(f"Batch not found: {batch_id}")

    for file in batch_folder.glob("*.csv"):
        dataset = file.stem
        df = pd.read_csv(file)

        df["batch_id"] = batch_id

        staging_file = STAGING_DIR / f"{dataset}.csv"

        if staging_file.exists():
            existing = pd.read_csv(staging_file)
            combined = pd.concat(
                [existing, df],
                ignore_index=True
            )
        else:
            combined = df

        combined.to_csv(staging_file, index=False)

        key = PRIMARY_KEYS[dataset]

        core_file = CORE_DIR / f"{dataset}.csv"

        if core_file.exists():
            old_core = pd.read_csv(core_file)
            combined_core = pd.concat(
                [old_core, df],
                ignore_index=True
            )
        else:
            combined_core = df

        combined_core = combined_core.drop_duplicates(
            subset=[key],
            keep="last"
        )

        combined_core.to_csv(core_file, index=False)

        print(
            f"{dataset}: "
            f"Staging={len(combined)}, "
            f"Core={len(combined_core)}"
        )

if __name__ == "__main__":
    process_batch("B001")
    process_batch("B002")

    print("\nWarehouse loading completed successfully.")
