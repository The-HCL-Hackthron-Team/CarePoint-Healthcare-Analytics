CREATE OR REPLACE VIEW v_bill_recon AS
SELECT b.bill_id, b.patient_id, b.bill_date, b.bill_amount,
       CASE WHEN COUNT(p.payment_id) > 0 THEN b.bill_amount ELSE 0 END AS paid_amount,
       CASE WHEN COUNT(p.payment_id) > 0 THEN 0 ELSE b.bill_amount END AS outstanding,
       CASE WHEN COUNT(p.payment_id) > 0 THEN 'PAID' ELSE 'UNPAID' END AS bill_status
FROM billing b
LEFT JOIN payments p ON p.bill_id = b.bill_id AND p.payment_status = 'Paid'
GROUP BY b.bill_id, b.patient_id, b.bill_date, b.bill_amount;

-- source has no dispensing data, so this checks prescription against a completed appointment
CREATE OR REPLACE VIEW v_rx_recon AS
SELECT r.prescription_id, r.patient_id, r.medicine, r.quantity, r.prescription_date,
       CASE WHEN EXISTS (SELECT 1 FROM appointments a WHERE a.patient_id = r.patient_id
              AND a.status = 'Completed' AND a.appointment_date <= r.prescription_date)
            THEN 'LINKED' ELSE 'NO_PRIOR_VISIT' END AS rx_status
FROM prescriptions r;

CREATE OR REPLACE VIEW v_patient_journey AS
SELECT patient_id, 'Appointment' AS event_type, appointment_id AS event_id, appointment_date AS event_date, status AS detail FROM appointments
UNION ALL SELECT patient_id, 'Prescription', prescription_id, prescription_date, medicine FROM prescriptions
UNION ALL SELECT patient_id, 'Admission', admission_id, admission_date, ward FROM admissions
UNION ALL SELECT patient_id, 'Bill', bill_id, bill_date, CAST(bill_amount AS CHAR) FROM billing
UNION ALL SELECT patient_id, 'Lab test', test_id, NULL, CONCAT(test_name, ' - ', test_status) FROM lab_tests;
