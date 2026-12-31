from pathlib import Path
import mysql.connector
import yaml

ROOT = Path(__file__).resolve().parent.parent
CFG = yaml.safe_load((ROOT / "config.yaml").read_text())


def connect():
    return mysql.connector.connect(**CFG["db"])


def run_script(conn, path):
    cur = conn.cursor()
    lines = [l for l in (ROOT / path).read_text().splitlines() if not l.lstrip().startswith("--")]
    for stmt in "\n".join(lines).split(";"):
        if stmt.strip():
            cur.execute(stmt)
    conn.commit()
    cur.close()


def query(conn, sql, params=()):
    cur = conn.cursor(dictionary=True)
    cur.execute(sql, params)
    rows = cur.fetchall()
    cur.close()
    return rows
