-- patients with no appointment
SELECT p.* FROM patients p LEFT JOIN appointments a ON a.patient_id=p.patient_id WHERE a.appointment_id IS NULL;
-- bills with no successful payment
SELECT * FROM v_bill_recon WHERE bill_status='UNPAID';
-- prescriptions with no earlier completed appointment
SELECT * FROM v_rx_recon WHERE rx_status='NO_PRIOR_VISIT';
-- records rejected for a missing parent
SELECT * FROM quarantine;
