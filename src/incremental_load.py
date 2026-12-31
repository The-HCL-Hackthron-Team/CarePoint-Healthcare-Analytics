
import pandas as pd
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent.parent

CLEAN_DIR = BASE_DIR / "data" / "clean"
CORE_DIR = BASE_DIR / "data" / "core"
OUTPUT_DIR = BASE_DIR / "output" / "audit"

CORE_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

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

def load_batch(batch_id):
    batch_path = CLEAN_DIR / batch_id

    if not batch_path.exists():
        raise FileNotFoundError(f"Batch not found: {batch_id}")

    audit_records = []

    for file in batch_path.glob("*.csv"):
        dataset = file.stem
        key = PRIMARY_KEYS[dataset]

        incoming = pd.read_csv(file)
        incoming["batch_id"] = batch_id

        core_file = CORE_DIR / f"{dataset}.csv"

        if core_file.exists():
            existing = pd.read_csv(core_file)
        else:
            existing = pd.DataFrame(columns=incoming.columns)

        existing_ids = set(existing[key].dropna().astype(str))

        new_records = incoming[
            ~incoming[key].astype(str).isin(existing_ids)
        ]

        updated_core = pd.concat(
            [existing, new_records],
            ignore_index=True
        )

        updated_core.to_csv(core_file, index=False)

        audit_records.append({
            "batch_id": batch_id,
            "dataset": dataset,
            "incoming_rows": len(incoming),
            "new_rows": len(new_records),
            "skipped_duplicates": len(incoming) - len(new_records),
            "final_core_rows": len(updated_core),
            "processed_at": datetime.now().isoformat()
        })

        print(
            f"{dataset}: Incoming={len(incoming)}, "
            f"New={len(new_records)}, "
            f"Duplicates skipped={len(incoming)-len(new_records)}"
        )

    audit_file = OUTPUT_DIR / "incremental_load_audit.csv"

    new_audit = pd.DataFrame(audit_records)

    if audit_file.exists():
        old_audit = pd.read_csv(audit_file)
        new_audit = pd.concat(
            [old_audit, new_audit],
            ignore_index=True
        )

    new_audit.to_csv(audit_file, index=False)

    print(f"\nBatch {batch_id} loading completed.")

if __name__ == "__main__":
    load_batch("B001")
    load_batch("B002")
