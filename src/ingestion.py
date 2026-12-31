
import pandas as pd
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent.parent
BATCH_DIR = BASE_DIR / "data" / "raw" / "batches"
CLEAN_DIR = BASE_DIR / "data" / "clean"
OUTPUT_DIR = BASE_DIR / "output"

REJECT_DIR = OUTPUT_DIR / "rejected"
CLEAN_DIR.mkdir(parents=True, exist_ok=True)
REJECT_DIR.mkdir(parents=True, exist_ok=True)

REQUIRED_COLUMNS = {
    "patients": ["patient_id", "patient_name", "age", "gender"],
    "doctors": ["doctor_id", "doctor_name", "department"],
    "appointments": [
        "appointment_id", "patient_id", "doctor_id",
        "appointment_date", "status"
    ],
    "prescriptions": [
        "prescription_id", "patient_id", "medicine", "quantity"
    ],
    "billing": ["bill_id", "patient_id", "bill_amount"],
    "payments": ["payment_id", "bill_id", "payment_method"],
    "departments": ["department_id", "department_name"],
    "lab_tests": ["test_id", "patient_id", "test_name"],
    "admissions": ["admission_id", "patient_id", "admission_date"],
    "staff": ["staff_id", "staff_name", "role"]
}

def validate_data(df, dataset):
    required = REQUIRED_COLUMNS[dataset]

    missing_columns = set(required) - set(df.columns)
    if missing_columns:
        raise ValueError(
            f"{dataset}: Missing columns {missing_columns}"
        )

    reasons = pd.Series("", index=df.index, dtype="object")

    # Check required fields
    for column in required:
        invalid = df[column].isna() | (
            df[column].astype(str).str.strip() == ""
        )
        reasons.loc[invalid] += f"{column} is missing; "

    # Dataset-specific checks
    if dataset == "patients":
        age = pd.to_numeric(df["age"], errors="coerce")
        invalid = age.isna() | ~age.between(0, 120)
        reasons.loc[invalid] += "Invalid age; "

    if dataset == "prescriptions":
        quantity = pd.to_numeric(df["quantity"], errors="coerce")
        invalid = quantity.isna() | (quantity <= 0)
        reasons.loc[invalid] += "Invalid quantity; "

    if dataset == "billing":
        amount = pd.to_numeric(df["bill_amount"], errors="coerce")
        invalid = amount.isna() | (amount < 0)
        reasons.loc[invalid] += "Invalid bill amount; "

    if dataset == "appointments":
        valid_status = ["Completed", "Scheduled", "Cancelled"]
        invalid = ~df["status"].isin(valid_status)
        reasons.loc[invalid] += "Invalid appointment status; "

    valid = reasons == ""
    clean_df = df.loc[valid].copy()
    rejected_df = df.loc[~valid].copy()

    rejected_df["rejection_reason"] = reasons.loc[~valid]

    return clean_df, rejected_df

def run_ingestion(batch_id):
    batch_path = BATCH_DIR / batch_id

    if not batch_path.exists():
        raise FileNotFoundError(f"Batch not found: {batch_path}")

    summary = []

    for file in batch_path.glob("*.csv"):
        dataset = file.stem

        if dataset not in REQUIRED_COLUMNS:
            print(f"Skipping unknown dataset: {file.name}")
            continue

        df = pd.read_csv(file)
        clean_df, rejected_df = validate_data(df, dataset)

        clean_path = CLEAN_DIR / batch_id
        reject_path = REJECT_DIR / batch_id

        clean_path.mkdir(parents=True, exist_ok=True)
        reject_path.mkdir(parents=True, exist_ok=True)

        clean_df.to_csv(clean_path / file.name, index=False)
        rejected_df.to_csv(reject_path / file.name, index=False)

        summary.append({
            "batch_id": batch_id,
            "dataset": dataset,
            "source_rows": len(df),
            "valid_rows": len(clean_df),
            "rejected_rows": len(rejected_df),
            "processed_at": datetime.now().isoformat()
        })

        print(
            f"{dataset}: Source={len(df)}, "
            f"Valid={len(clean_df)}, "
            f"Rejected={len(rejected_df)}"
        )

    summary_path = OUTPUT_DIR / f"{batch_id}_summary.csv"
    pd.DataFrame(summary).to_csv(summary_path, index=False)

    print(f"\nIngestion completed: {batch_id}")
    print(f"Summary saved: {summary_path}")

if __name__ == "__main__":
    run_ingestion("B001")
    run_ingestion("B002")
