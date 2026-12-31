"""Quality gate. Usage: python src/publish.py B001"""
import re
import sys

import pandas as pd

from db import CFG, ROOT, connect, query, run_script
from load import TABLES

batch = sys.argv[1] if len(sys.argv) > 1 else sys.exit("Usage: python src/publish.py B001")
conn = connect()
run_script(conn, "sql/views.sql")
runs = query(conn, "SELECT * FROM etl_run WHERE batch_id=%s", (batch,))
problems = []

failed = [r["source_name"] for r in runs if r["status"] != "SUCCESS"]
missing = set(TABLES) - {r["source_name"] for r in runs}
if failed:
    problems.append(f"failed tables: {failed}")
earlier = query(conn, "SELECT batch_id, source_name FROM etl_run WHERE status='FAILED' AND batch_id<>%s", (batch,))
if earlier:
    problems.append("unrecovered load: " + ", ".join(f"{r['batch_id']} {r['source_name']}" for r in earlier))
if missing:
    problems.append(f"tables not loaded: {sorted(missing)}")

total = sum(r["source_rows"] for r in runs)
rejected = sum(r["rejected"] for r in runs)
summary = ROOT / CFG["summary_dir"] / f"{batch}_summary.csv"
if summary.exists():  # rows rejected by the cleaning step
    s = pd.read_csv(summary)
    total += int(s.rejected_rows.sum())
    rejected += int(s.rejected_rows.sum())
pct = 100 * rejected / total if total else 0
if pct > CFG["max_reject_pct"]:
    problems.append(f"reject percent {pct:.1f} above {CFG['max_reject_pct']}")

r = query(conn, "SELECT (SELECT COALESCE(SUM(bill_amount),0) FROM billing) AS billed, "
                "(SELECT COALESCE(SUM(paid_amount+outstanding),0) FROM v_bill_recon) AS recon")[0]
if r["billed"] != r["recon"]:
    problems.append("payment reconciliation mismatch")

if problems:
    sys.exit("BLOCKED: " + "; ".join(problems))

text = (ROOT / "sql/queries.sql").read_text()
blocks = re.findall(r"-- (q\d\d_\w+):[^\n]*\n(.*?);", text, re.S)
cur = conn.cursor()
swaps = []
for name, sql in blocks:
    live, new, old = f"pub_{name}", f"pub_{name}_new", f"pub_{name}_old"
    cur.execute(f"DROP TABLE IF EXISTS {new}, {old}")
    cur.execute(f"CREATE TABLE {new} AS {sql}")
    cur.execute(f"CREATE TABLE IF NOT EXISTS {live} LIKE {new}")
    swaps += [f"{live} TO {old}", f"{new} TO {live}"]
cur.execute("RENAME TABLE " + ", ".join(swaps))  # atomic: all tables switch together
for name, _ in blocks:
    cur.execute(f"DROP TABLE pub_{name}_old")
cur.execute("CREATE TABLE IF NOT EXISTS publish_log (batch_id VARCHAR(10), reject_pct DECIMAL(5,2), "
            "published_at DATETIME DEFAULT CURRENT_TIMESTAMP)")
cur.execute("INSERT INTO publish_log (batch_id, reject_pct) VALUES (%s,%s)", (batch, round(pct, 2)))
conn.commit()
print(f"PUBLISHED {len(blocks)} tables for {batch}")
