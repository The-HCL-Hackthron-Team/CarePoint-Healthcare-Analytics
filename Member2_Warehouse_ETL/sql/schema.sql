CREATE TABLE IF NOT EXISTS departments (
  department_id VARCHAR(10) PRIMARY KEY,
  department_name VARCHAR(50) NOT NULL UNIQUE);
CREATE TABLE IF NOT EXISTS patients (
  patient_key INT AUTO_INCREMENT PRIMARY KEY,
  patient_id VARCHAR(10) NOT NULL UNIQUE,
  patient_name VARCHAR(100) NOT NULL,
  age INT NOT NULL CHECK (age BETWEEN 0 AND 120),
  gender VARCHAR(10) NOT NULL,
  city VARCHAR(50),
  registration_date DATE);
CREATE TABLE IF NOT EXISTS doctors (
  doctor_id VARCHAR(10) PRIMARY KEY,
  doctor_name VARCHAR(100) NOT NULL,
  department VARCHAR(50) NOT NULL,
  experience_years INT,
  FOREIGN KEY (department) REFERENCES departments(department_name));
CREATE TABLE IF NOT EXISTS staff (
  staff_id VARCHAR(10) PRIMARY KEY,
  staff_name VARCHAR(100) NOT NULL,
  role VARCHAR(30) NOT NULL);
CREATE TABLE IF NOT EXISTS appointments (
  appointment_id VARCHAR(10) PRIMARY KEY,
  patient_id VARCHAR(10) NOT NULL,
  doctor_id VARCHAR(10) NOT NULL,
  appointment_date DATE NOT NULL,
  status VARCHAR(15) NOT NULL CHECK (status IN ('Completed','Scheduled','Cancelled')),
  FOREIGN KEY (patient_id) REFERENCES patients(patient_id),
  FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id),
  INDEX ix_appt_date (appointment_date));
CREATE TABLE IF NOT EXISTS prescriptions (
  prescription_id VARCHAR(10) PRIMARY KEY,
  patient_id VARCHAR(10) NOT NULL,
  medicine VARCHAR(50) NOT NULL,
  quantity INT NOT NULL CHECK (quantity > 0),
  prescription_date DATE,
  FOREIGN KEY (patient_id) REFERENCES patients(patient_id));
CREATE TABLE IF NOT EXISTS lab_tests (
  test_id VARCHAR(10) PRIMARY KEY,
  patient_id VARCHAR(10) NOT NULL,
  test_name VARCHAR(50) NOT NULL,
  test_status VARCHAR(15),
  FOREIGN KEY (patient_id) REFERENCES patients(patient_id));
CREATE TABLE IF NOT EXISTS admissions (
  admission_id VARCHAR(10) PRIMARY KEY,
  patient_id VARCHAR(10) NOT NULL,
  admission_date DATE NOT NULL,
  ward VARCHAR(20),
  FOREIGN KEY (patient_id) REFERENCES patients(patient_id));
CREATE TABLE IF NOT EXISTS billing (
  bill_id VARCHAR(10) PRIMARY KEY,
  patient_id VARCHAR(10) NOT NULL,
  bill_amount DECIMAL(12,2) NOT NULL CHECK (bill_amount >= 0),
  bill_date DATE,
  FOREIGN KEY (patient_id) REFERENCES patients(patient_id),
  INDEX ix_bill_date (bill_date));
CREATE TABLE IF NOT EXISTS payments (
  payment_id VARCHAR(10) PRIMARY KEY,
  bill_id VARCHAR(10) NOT NULL,
  payment_method VARCHAR(10) NOT NULL,
  payment_status VARCHAR(10),
  FOREIGN KEY (bill_id) REFERENCES billing(bill_id));
CREATE TABLE IF NOT EXISTS quarantine (
  id INT AUTO_INCREMENT PRIMARY KEY,
  batch_id VARCHAR(10), source_table VARCHAR(30), business_key VARCHAR(20),
  reason_code VARCHAR(40), payload TEXT,
  UNIQUE (batch_id, source_table, business_key));
CREATE TABLE IF NOT EXISTS etl_run (
  batch_id VARCHAR(10), source_name VARCHAR(30),
  status VARCHAR(10) NOT NULL,
  source_rows INT DEFAULT 0, inserted INT DEFAULT 0, updated INT DEFAULT 0,
  unchanged INT DEFAULT 0, rejected INT DEFAULT 0,
  message VARCHAR(500), run_at DATETIME NOT NULL,
  PRIMARY KEY (batch_id, source_name));
CREATE TABLE IF NOT EXISTS etl_watermark (
  source_name VARCHAR(30) PRIMARY KEY,
  last_batch VARCHAR(10) NOT NULL, loaded_at DATETIME NOT NULL);
