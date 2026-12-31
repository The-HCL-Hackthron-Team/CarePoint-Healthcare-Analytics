
import pandas as pd
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "output"

summary_files = [
    OUTPUT_DIR / "B001_summary.csv",
    OUTPUT_DIR / "B002_summary.csv"
]

audit_records = []

for file in summary_files:
    if not file.exists():
        print(f"Missing summary: {file.name}")
        continue

    df = pd.read_csv(file)

    for _, row in df.iterrows():
        source = int(row["source_rows"])
        valid = int(row["valid_rows"])
        rejected = int(row["rejected_rows"])

        audit_records.append({
            "batch_id": row["batch_id"],
            "dataset": row["dataset"],
            "source_rows": source,
            "valid_rows": valid,
            "rejected_rows": rejected,
            "reconciliation_passed": source == valid + rejected,
            "quality_percentage": (
                round(valid / source * 100, 2) if source else 0
            ),
            "audited_at": datetime.now().isoformat()
        })

audit = pd.DataFrame(audit_records)

audit_dir = OUTPUT_DIR / "audit"
audit_dir.mkdir(parents=True, exist_ok=True)

audit.to_csv(audit_dir / "batch_audit.csv", index=False)

print("\nBATCH AUDIT RESULTS")
print(audit.to_string(index=False))

print("\nTotal source records:", audit["source_rows"].sum())
print("Total valid records:", audit["valid_rows"].sum())
print("Total rejected records:", audit["rejected_rows"].sum())
print(
    "All reconciliation checks passed:",
    audit["reconciliation_passed"].all()
)
print("\nAudit report generated successfully.")
