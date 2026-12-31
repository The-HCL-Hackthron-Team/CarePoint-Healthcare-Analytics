import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.append(str(Path(__file__).resolve().parent.parent / "src"))
from db import connect, query

st.set_page_config(page_title="CarePoint Dashboard", layout="wide")
conn = connect()


def table(sql):
    df = pd.DataFrame(query(conn, sql))
    for c in df.columns:  # MySQL returns DECIMAL objects, charts need numbers
        try:
            df[c] = pd.to_numeric(df[c])
        except (ValueError, TypeError):
            pass
    return df


st.title("CarePoint Healthcare Operations")
try:
    last = query(conn, "SELECT * FROM publish_log ORDER BY published_at DESC LIMIT 1")[0]
except Exception:
    st.warning("Nothing published yet. Run python src/publish.py B001")
    st.stop()

latest = query(conn, "SELECT batch_id, SUM(status='FAILED') AS failed FROM etl_run "
                     "GROUP BY batch_id ORDER BY MAX(run_at) DESC LIMIT 1")[0]
st.caption(f"Data as of {last['published_at']} | batch {last['batch_id']} | reject percent {last['reject_pct']}")
if latest["failed"]:
    st.error(f"Batch {latest['batch_id']} has a failed load. Showing the last published data.")
else:
    st.success("Quality gate passed")

k = query(conn, "SELECT * FROM pub_q01_kpis")[0]
tiles = [("Patients", k["patients"]), ("Appointments", k["appointments"]), ("Admissions", k["admissions"]),
         ("Pending labs", k["pending_labs"]), ("Billed", f"₹{k['billed']:,.0f}"),
         ("Collected", f"₹{k['collected']:,.0f}"), ("Outstanding", f"₹{k['outstanding']:,.0f}")]
for row in (tiles[:4], tiles[4:]):
    for col, (label, value) in zip(st.columns(len(row)), row):
        col.metric(label, value)

st.subheader("Departments")
dept = table("SELECT * FROM pub_q02_department ORDER BY appointments DESC")
st.dataframe(dept, hide_index=True)
st.plotly_chart(px.bar(dept, x="department", y=["completed", "cancelled"], barmode="group"))

left, right = st.columns(2)
left.plotly_chart(px.line(table("SELECT * FROM pub_q04_appt_trend ORDER BY month"),
                          x="month", y="appointments", title="Appointments by month", markers=True))
right.plotly_chart(px.line(table("SELECT * FROM pub_q05_bill_trend ORDER BY month"),
                           x="month", y=["billed", "collected"], title="Billing and collection", markers=True))
conn.close()
