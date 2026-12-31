
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
BATCH_DIR = RAW_DIR / "batches"

BATCH_DIR.mkdir(parents=True, exist_ok=True)

files = list(RAW_DIR.glob("*.csv"))

for file in files:
    df = pd.read_csv(file)

    split_index = int(len(df) * 0.7)

    batch_1 = df.iloc[:split_index].copy()
    batch_2 = df.iloc[split_index:].copy()

    folder_1 = BATCH_DIR / "B001"
    folder_2 = BATCH_DIR / "B002"

    folder_1.mkdir(parents=True, exist_ok=True)
    folder_2.mkdir(parents=True, exist_ok=True)

    batch_1.to_csv(folder_1 / file.name, index=False)
    batch_2.to_csv(folder_2 / file.name, index=False)

    print(
        f"{file.name}: "
        f"B001 = {len(batch_1)} rows, "
        f"B002 = {len(batch_2)} rows"
    )

print("\nB001 and B002 batches created successfully.")
