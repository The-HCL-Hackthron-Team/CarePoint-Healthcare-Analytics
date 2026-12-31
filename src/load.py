"""Extract clean CSVs, transform, and upsert into MySQL. One transaction per table."""
import json
from datetime import date, datetime
from decimal import Decimal

import pandas as pd

from db import CFG, ROOT, query

# parents first: table -> (primary key, business columns, foreign keys)
TABLES = {
    "departments": ("department_id", ["department_id", "department_name"], {}),
    "patients": ("patient_id", ["patient_id", "patient_name", "age", "gender", "city", "registration_date"], {}),
    "doctors": ("doctor_id", ["doctor_id", "doctor_name", "department", "experience_years"],
                {"department": ("departments", "department_name")}),
    "staff": ("staff_id", ["staff_id", "staff_name", "role"], {}),
    "appointments": ("appointment_id", ["appointment_id", "patient_id", "doctor_id", "appointment_date", "status"],
                     {"patient_id": ("patients", "patient_id"), "doctor_id": ("doctors", "doctor_id")}),
    "prescriptions": ("prescription_id", ["prescription_id", "patient_id", "medicine", "quantity", "prescription_date"],
                      {"patient_id": ("patients", "patient_id")}),
    "lab_tests": ("test_id", ["test_id", "patient_id", "test_name", "test_status"],
                  {"patient_id": ("patients", "patient_id")}),
    "admissions": ("admission_id", ["admission_id", "patient_id", "admission_date", "ward"],
                   {"patient_id": ("patients", "patient_id")}),
    "billing": ("bill_id", ["bill_id", "patient_id", "bill_amount", "bill_date"],
                {"patient_id": ("patients", "patient_id")}),
    "payments": ("payment_id", ["payment_id", "bill_id", "payment_method", "payment_status"],
                 {"bill_id": ("billing", "bill_id")}),
}
# master data is read from every clean batch, so transactions never miss a parent
MASTERS = {"departments", "patients", "doctors", "staff"}


def extract(batch, table):
    base = ROOT / CFG["clean_dir"]
    if not (base / batch).is_dir():
        raise FileNotFoundError(f"No clean batch {batch}")
    folders = sorted(p for p in base.iterdir() if p.is_dir()) if table in MASTERS else [base / batch]
    files = [f / f"{table}.csv" for f in folders if (f / f"{table}.csv").exists()]
    if not files:
        return pd.DataFrame()
    return pd.concat([pd.read_csv(f, dtype=str) for f in files], ignore_index=True)


def transform(df, table):
    key, cols, _ = TABLES[table]
    if df.empty:
        return []
    df = df[cols].drop_duplicates(subset=[key], keep="last")
    return [{c: (None if pd.isna(v) or str(v).strip() == "" else str(v).strip()) for c, v in r.items()}
            for r in df.to_dict("records")]


def same(old, new):
    if old is None or new is None:
        return old is new
    if isinstance(old, (int, float, Decimal)):
        return float(old) == float(new)
    if isinstance(old, date):
        return old.isoformat() == new
    return str(old) == new


def log(cur, batch, table, status, n=0, ins=0, upd=0, unc=0, rej=0, msg=None):
    cur.execute("REPLACE INTO etl_run VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                (batch, table, status, n, ins, upd, unc, rej, msg, datetime.now()))


def load_table(conn, batch, table, fail=False):
    key, cols, fks = TABLES[table]
    rows = transform(extract(batch, table), table)
    cur = conn.cursor()
    try:
        parents = {c: {r[pc] for r in query(conn, f"SELECT {pc} FROM {pt}")} for c, (pt, pc) in fks.items()}
        existing = {r[key]: r for r in query(conn, f"SELECT * FROM {table}")}
        good, ins, upd, unc, rej = [], 0, 0, 0, 0
        for row in rows:
            missing = [c for c in fks if row[c] not in parents[c]]
            if missing:
                rej += 1
                cur.execute("REPLACE INTO quarantine (batch_id,source_table,business_key,reason_code,payload) "
                            "VALUES (%s,%s,%s,%s,%s)",
                            (batch, table, row[key], "MISSING_" + missing[0].upper(), json.dumps(row)))
                continue
            old = existing.get(row[key])
            if old is None:
                ins += 1
            elif all(same(old[c], row[c]) for c in cols):
                unc += 1
                continue
            else:
                upd += 1
            good.append(tuple(row[c] for c in cols))
        if good:
            updates = ",".join(f"{c}=VALUES({c})" for c in cols if c != key)
            cur.executemany(f"INSERT INTO {table} ({','.join(cols)}) VALUES ({','.join(['%s'] * len(cols))}) "
                            f"ON DUPLICATE KEY UPDATE {updates}", good)
        if fail:
            raise RuntimeError("Forced failure for incident 5")
        cur.execute("REPLACE INTO etl_watermark VALUES (%s,%s,%s)", (table, batch, datetime.now()))
        log(cur, batch, table, "SUCCESS", len(rows), ins, upd, unc, rej)
        conn.commit()
        print(f"{table}: rows={len(rows)} inserted={ins} updated={upd} unchanged={unc} rejected={rej}")
    except Exception as e:
        conn.rollback()
        log(cur, batch, table, "FAILED", len(rows), msg=str(e)[:500])
        conn.commit()
        raise
    finally:
        cur.close()
