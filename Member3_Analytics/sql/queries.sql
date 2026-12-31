-- q01_kpis: Headline KPIs
SELECT (SELECT COUNT(*) FROM patients) AS patients, (SELECT COUNT(*) FROM appointments) AS appointments, (SELECT COUNT(*) FROM admissions) AS admissions, (SELECT COUNT(*) FROM lab_tests WHERE test_status='Pending') AS pending_labs, (SELECT SUM(bill_amount) FROM billing) AS billed, (SELECT SUM(paid_amount) FROM v_bill_recon) AS collected, (SELECT SUM(outstanding) FROM v_bill_recon) AS outstanding;

-- q02_department: Workload by department
SELECT d.department, COUNT(a.appointment_id) AS appointments, COALESCE(SUM(a.status='Completed'),0) AS completed, COALESCE(SUM(a.status='Cancelled'),0) AS cancelled FROM doctors d LEFT JOIN appointments a ON a.doctor_id=d.doctor_id GROUP BY d.department ORDER BY appointments DESC;

-- q03_appt_status: Appointments by status
SELECT status, COUNT(*) AS total FROM appointments GROUP BY status ORDER BY total DESC;

-- q04_appt_trend: Monthly appointments
SELECT DATE_FORMAT(appointment_date,'%Y-%m') AS month, COUNT(*) AS appointments FROM appointments GROUP BY month ORDER BY month;

-- q05_bill_trend: Monthly billing and collection
SELECT DATE_FORMAT(bill_date,'%Y-%m') AS month, SUM(bill_amount) AS billed, SUM(paid_amount) AS collected FROM v_bill_recon GROUP BY month ORDER BY month;

-- q06_top_doctors: Busiest doctors
SELECT d.doctor_id, d.doctor_name, d.department, COUNT(*) AS completed FROM appointments a JOIN doctors d ON d.doctor_id=a.doctor_id WHERE a.status='Completed' GROUP BY d.doctor_id, d.doctor_name, d.department ORDER BY completed DESC, d.doctor_id LIMIT 10;

-- q07_city: Patients by city
SELECT city, COUNT(*) AS patients FROM patients GROUP BY city ORDER BY patients DESC;

-- q08_lab: Lab backlog by test
SELECT test_name, COUNT(*) AS total, SUM(test_status='Pending') AS pending FROM lab_tests GROUP BY test_name ORDER BY total DESC;

-- q09_bill_recon: Bill reconciliation
SELECT bill_status, COUNT(*) AS bills, SUM(bill_amount) AS billed, SUM(outstanding) AS outstanding FROM v_bill_recon GROUP BY bill_status;

-- q10_payment_method: Payment method against status
SELECT payment_method, payment_status, COUNT(*) AS total FROM payments GROUP BY payment_method, payment_status ORDER BY payment_method, payment_status;

-- q11_ward: Admissions by ward
SELECT ward, COUNT(*) AS admissions FROM admissions GROUP BY ward ORDER BY admissions DESC;

-- q12_medicine: Medicine demand
SELECT medicine, COUNT(*) AS prescriptions, SUM(quantity) AS units FROM prescriptions GROUP BY medicine ORDER BY units DESC;

