
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CORE_DIR = BASE_DIR / "data" / "core"
OUTPUT_DIR = BASE_DIR / "output" / "analytics"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def load_data(name):
    return pd.read_csv(CORE_DIR / f"{name}.csv")

def save_report(name, df):
    path = OUTPUT_DIR / f"{name}.csv"
    df.to_csv(path, index=False)
    print(f"Saved: {path.name}")

# Load datasets
patients = load_data("patients")
doctors = load_data("doctors")
appointments = load_data("appointments")
billing = load_data("billing")
payments = load_data("payments")
departments = load_data("departments")
lab_tests = load_data("lab_tests")
admissions = load_data("admissions")

# 1. Overall hospital KPIs
kpis = pd.DataFrame([{
    "total_patients": len(patients),
    "total_doctors": len(doctors),
    "total_departments": len(departments),
    "total_appointments": len(appointments),
    "total_billing_amount": billing["bill_amount"].sum(),
    "total_admissions": len(admissions)
}])
save_report("hospital_kpis", kpis)

# 2. Appointment status summary
appointment_summary = (
    appointments.groupby("status")
    .size()
    .reset_index(name="appointment_count")
)
save_report("appointment_summary", appointment_summary)

# 3. Department-wise doctor count
department_summary = (
    doctors.groupby("department")
    .size()
    .reset_index(name="doctor_count")
)
save_report("department_summary", department_summary)

# 4. Payment status summary
payment_summary = (
    payments.groupby("payment_status")
    .size()
    .reset_index(name="payment_count")
)
save_report("payment_summary", payment_summary)

# 5. Lab test summary
lab_summary = (
    lab_tests.groupby("test_status")
    .size()
    .reset_index(name="test_count")
)
save_report("lab_summary", lab_summary)

# 6. Admission ward summary
admission_summary = (
    admissions.groupby("ward")
    .size()
    .reset_index(name="admission_count")
)
save_report("admission_summary", admission_summary)

# 7. Billing summary
billing_summary = pd.DataFrame([{
    "total_bills": len(billing),
    "total_amount": billing["bill_amount"].sum(),
    "average_bill_amount": billing["bill_amount"].mean()
}])
save_report("billing_summary", billing_summary)

# 8. Patient city summary
city_summary = (
    patients.groupby("city")
    .size()
    .reset_index(name="patient_count")
)
save_report("city_summary", city_summary)

print("\nAnalytics generation completed successfully.")
