
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CORE_DIR = BASE_DIR / "data" / "core"

st.set_page_config(
    page_title="CarePoint Healthcare Dashboard",
    page_icon="🏥",
    layout="wide"
)

@st.cache_data
def load_data(name):
    return pd.read_csv(CORE_DIR / f"{name}.csv")

# Load datasets
patients = load_data("patients")
doctors = load_data("doctors")
appointments = load_data("appointments")
billing = load_data("billing")
payments = load_data("payments")
admissions = load_data("admissions")
lab_tests = load_data("lab_tests")

# Dashboard heading
st.title("🏥 CarePoint Healthcare Analytics")
st.caption("Hospital operations and performance dashboard")

# KPI cards
st.subheader("Hospital Overview")

c1, c2, c3 = st.columns(3)
c1.metric("Total Patients", len(patients))
c2.metric("Total Doctors", len(doctors))
c3.metric("Total Appointments", len(appointments))

c4, c5, c6 = st.columns(3)
c4.metric("Total Admissions", len(admissions))
c5.metric("Total Billing", f"₹{billing['bill_amount'].sum():,.0f}")
c6.metric("Total Lab Tests", len(lab_tests))

st.divider()

# Appointment analysis
st.subheader("Appointment Analysis")

appointment_counts = (
    appointments.groupby("status")
    .size()
    .reset_index(name="count")
)

fig1 = px.bar(
    appointment_counts,
    x="status",
    y="count",
    color="status",
    title="Appointments by Status"
)

st.plotly_chart(fig1, use_container_width=True)

# Department analysis
st.subheader("Department-wise Doctors")

department_counts = (
    doctors.groupby("department")
    .size()
    .reset_index(name="doctor_count")
)

fig2 = px.pie(
    department_counts,
    names="department",
    values="doctor_count",
    title="Doctors by Department"
)

st.plotly_chart(fig2, use_container_width=True)

# Payment analysis
st.subheader("Payment Status")

payment_counts = (
    payments.groupby("payment_status")
    .size()
    .reset_index(name="count")
)

fig3 = px.bar(
    payment_counts,
    x="payment_status",
    y="count",
    color="payment_status",
    title="Payment Distribution"
)

st.plotly_chart(fig3, use_container_width=True)

# Admissions analysis
st.subheader("Admissions by Ward")

ward_counts = (
    admissions.groupby("ward")
    .size()
    .reset_index(name="count")
)

fig4 = px.bar(
    ward_counts,
    x="ward",
    y="count",
    title="Ward-wise Admissions"
)

st.plotly_chart(fig4, use_container_width=True)

# Lab test analysis
st.subheader("Laboratory Test Analysis")

lab_counts = (
    lab_tests.groupby("test_status")
    .size()
    .reset_index(name="count")
)

fig5 = px.pie(
    lab_counts,
    names="test_status",
    values="count",
    title="Lab Test Status Distribution"
)

st.plotly_chart(fig5, use_container_width=True)

# Patient records with search
st.subheader("Patient Records")

search = st.text_input(
    "Search patient by ID or name",
    placeholder="Example: P001"
)

filtered_patients = patients.copy()

if search:
    filtered_patients = filtered_patients[
        filtered_patients["patient_id"].astype(str).str.contains(
            search, case=False, na=False
        )
        | filtered_patients["patient_name"].astype(str).str.contains(
            search, case=False, na=False
        )
    ]

st.write(f"Matching patients: {len(filtered_patients)}")

st.dataframe(
    filtered_patients,
    use_container_width=True,
    hide_index=True
)

# Download patient report
csv_data = filtered_patients.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Patient Report",
    data=csv_data,
    file_name="carepoint_patient_report.csv",
    mime="text/csv"
)

st.divider()

st.success("CarePoint dashboard loaded successfully.")

st.caption("CarePoint Healthcare Analytics | Synthetic project data")
