"""Builds simulated batch B003: late lab results, bill corrections, a repeated payment file."""
import pandas as pd
from db import CFG, ROOT

base = ROOT / CFG["clean_dir"]
out = base / "B003"
out.mkdir(exist_ok=True)


def read(name):
    return pd.concat([pd.read_csv(base / b / f"{name}.csv") for b in ("B001", "B002")], ignore_index=True)


labs = read("lab_tests")
late = labs[labs.test_status == "Pending"].head(20).assign(test_status="Completed")
late.to_csv(out / "lab_tests.csv", index=False)

bills = read("billing").head(10).copy()
bills["bill_amount"] -= 100
bills.to_csv(out / "billing.csv", index=False)

read("payments").head(20).to_csv(out / "payments.csv", index=False)
print(f"B003: {len(late)} late lab results, {len(bills)} bill corrections, 20 repeated payments")
