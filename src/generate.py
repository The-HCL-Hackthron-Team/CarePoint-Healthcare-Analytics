
import pandas as pd
from pathlib import Path
from datetime import date, timedelta
import random

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

random.seed(42)

def save_csv(name, records):
    path = RAW_DIR / f"{name}.csv"
    pd.DataFrame(records).to_csv(path, index=False)
    print(f"Created: {path.name} ({len(records)} rows)")

# 1. Patients
patients = []
for i in range(1, 101):
    patients.append({
        "patient_id": f"P{i:03}",
        "patient_name": f"Patient_{i}",
        "age": random.randint(1, 90),
        "gender": random.choice(["Male", "Female", "Other"]),
        "city": random.choice(["Bengaluru", "Mysuru", "Chennai", "Hyderabad"]),
        "registration_date": (
            date(2026, 1, 1) + timedelta(days=random.randint(0, 300))
        ).isoformat()
    })

# 2. Doctors
departments = ["Cardiology", "Neurology", "Orthopedics", "Pediatrics", "General"]
doctors = []
for i in range(1, 21):
    doctors.append({
        "doctor_id": f"D{i:03}",
        "doctor_name": f"Doctor_{i}",
        "department": random.choice(departments),
        "experience_years": random.randint(1, 30)
    })

# 3. Appointments
appointments = []
for i in range(1, 201):
    appointments.append({
        "appointment_id": f"A{i:04}",
        "patient_id": random.choice(patients)["patient_id"],
        "doctor_id": random.choice(doctors)["doctor_id"],
        "appointment_date": (
            date(2026, 1, 1) + timedelta(days=random.randint(0, 300))
        ).isoformat(),
        "status": random.choice(["Completed", "Scheduled", "Cancelled"])
    })

# 4. Prescriptions
medicines = ["Medicine_A", "Medicine_B", "Medicine_C", "Medicine_D"]
prescriptions = []
for i in range(1, 151):
    prescriptions.append({
        "prescription_id": f"PR{i:04}",
        "patient_id": random.choice(patients)["patient_id"],
        "medicine": random.choice(medicines),
        "quantity": random.randint(1, 30),
        "prescription_date": (
            date(2026, 1, 1) + timedelta(days=random.randint(0, 300))
        ).isoformat()
    })

# 5. Billing
billing = []
for i in range(1, 151):
    billing.append({
        "bill_id": f"B{i:04}",
        "patient_id": random.choice(patients)["patient_id"],
        "bill_amount": random.randint(500, 15000),
        "bill_date": (
            date(2026, 1, 1) + timedelta(days=random.randint(0, 300))
        ).isoformat()
    })

# 6. Payments
payments = []
for i in range(1, 151):
    payments.append({
        "payment_id": f"PAY{i:04}",
        "bill_id": f"B{i:04}",
        "payment_method": random.choice(["Cash", "Card", "UPI"]),
        "payment_status": random.choice(["Paid", "Pending", "Failed"])
    })

# 7. Departments
department_data = [
    {"department_id": f"DEP{i:02}", "department_name": name}
    for i, name in enumerate(departments, start=1)
]

# 8. Lab tests
lab_tests = []
for i in range(1, 101):
    lab_tests.append({
        "test_id": f"T{i:04}",
        "patient_id": random.choice(patients)["patient_id"],
        "test_name": random.choice(["Blood Test", "X-Ray", "MRI", "ECG"]),
        "test_status": random.choice(["Completed", "Pending"])
    })

# 9. Admissions
admissions = []
for i in range(1, 51):
    admissions.append({
        "admission_id": f"ADM{i:03}",
        "patient_id": random.choice(patients)["patient_id"],
        "admission_date": (
            date(2026, 1, 1) + timedelta(days=random.randint(0, 300))
        ).isoformat(),
        "ward": random.choice(["General", "ICU", "Private"])
    })

# 10. Staff
staff = []
for i in range(1, 31):
    staff.append({
        "staff_id": f"S{i:03}",
        "staff_name": f"Staff_{i}",
        "role": random.choice(["Nurse", "Receptionist", "Technician"])
    })

datasets = {
    "patients": patients,
    "doctors": doctors,
    "appointments": appointments,
    "prescriptions": prescriptions,
    "billing": billing,
    "payments": payments,
    "departments": department_data,
    "lab_tests": lab_tests,
    "admissions": admissions,
    "staff": staff
}

if __name__ == "__main__":
    for name, records in datasets.items():
        save_csv(name, records)

    print("\nAll 10 synthetic healthcare datasets generated successfully.")
