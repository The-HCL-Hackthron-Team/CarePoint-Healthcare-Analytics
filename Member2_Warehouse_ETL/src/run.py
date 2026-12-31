"""Usage: python src/run.py B001 [--fail-at billing] [--force]"""
import argparse
import sys

from db import connect, query, run_script
from load import TABLES, load_table

p = argparse.ArgumentParser()
p.add_argument("batch")
p.add_argument("--fail-at", choices=TABLES)
p.add_argument("--force", action="store_true", help="reload tables already marked SUCCESS")
a = p.parse_args()

conn = connect()
run_script(conn, "sql/schema.sql")
done = {r["source_name"] for r in query(
    conn, "SELECT source_name FROM etl_run WHERE batch_id=%s AND status='SUCCESS'", (a.batch,))}
for table in TABLES:
    if table in done and not a.force:
        print(f"{table}: skipped, already loaded")
        continue
    try:
        load_table(conn, a.batch, table, fail=(table == a.fail_at))
    except Exception as e:
        sys.exit(f"{table} FAILED: {e}")
print(f"Batch {a.batch} loaded")
