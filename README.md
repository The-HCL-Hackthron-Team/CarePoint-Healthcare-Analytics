<<<<<<< HEAD
# CarePoint – Healthcare Data Engineering & Analytics Platform

## 1. Project Overview

CarePoint is a healthcare data engineering and analytics platform developed using Python, Pandas, Streamlit and Plotly.

The platform processes synthetic healthcare datasets through multiple data processing layers, performs data quality validation, supports batch-based incremental loading, and generates analytics through an interactive dashboard.

## 2. Objectives

- Generate and process healthcare datasets.
- Implement batch-based data ingestion.
- Validate records and identify rejected data.
- Build staging and core warehouse layers.
- Prevent duplicate records during incremental loading.
- Generate healthcare operational analytics.
- Display insights through an interactive dashboard.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Pipeline development |
| Pandas | Data processing |
| NumPy | Numerical operations |
| Streamlit | Dashboard development |
| Plotly | Interactive charts |
| CSV | Dataset storage |
| Git and GitHub | Version control |

## 4. Project Architecture

Raw Data → Clean Layer → Staging Layer → Core Layer → Analytics → Dashboard

### Raw Layer
Contains the original synthetic healthcare datasets and batch files.

### Clean Layer
Stores validated records and separates rejected records.

### Staging Layer
Stores validated records with batch identification.

### Core Layer
Contains consolidated datasets with primary-key-based duplicate prevention.

### Analytics Layer
Generates hospital KPIs, appointment summaries, billing summaries and other analytical reports.

### Dashboard Layer
Displays healthcare insights through interactive charts, KPI cards and searchable patient records.

## 5. Datasets

The project uses 10 synthetic datasets:

1. Patients
2. Doctors
3. Appointments
4. Prescriptions
5. Billing
6. Payments
7. Departments
8. Lab Tests
9. Admissions
10. Staff

## 6. Project Structure

```text
CarePoint/
├── dashboard/
│   └── app.py
├── data/
│   ├── raw/
│   │   └── batches/
│   ├── clean/
│   ├── staging/
│   └── core/
├── docs/
│   └── evidence/
├── output/
│   ├── analytics/
│   ├── audit/
│   └── rejected/
├── src/
│   ├── generate.py
│   ├── create_batches.py
│   ├── ingestion.py
│   ├── warehouse.py
│   ├── analytics.py
│   ├── audit.py
│   └── incremental_load.py
├── requirements.txt
└── README.md
```

## 7. Key Features

- Synthetic healthcare data generation.
- Two-batch ingestion: B001 and B002.
- Required-field and business-rule validation.
- Rejected-record tracking.
- Staging and core data warehouse layers.
- Primary-key-based duplicate prevention.
- Incremental loading audit.
- Automated analytics report generation.
- Interactive Streamlit dashboard.
- Patient search and CSV export.

## 8. Execution Instructions

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Generate datasets:

```powershell
python src/generate.py
```

Create batches:

```powershell
python src/create_batches.py
```

Run ingestion:

```powershell
python src/ingestion.py
```

Build warehouse:

```powershell
python src/warehouse.py
```

Generate analytics:

```powershell
python src/analytics.py
```

Generate audit report:

```powershell
python src/audit.py
```

Run incremental loading:

```powershell
python src/incremental_load.py
```

Launch dashboard:

```powershell
streamlit run dashboard/app.py
```

## 9. Initial Dataset Results

| Dataset | Total Records |
|---|---:|
| Patients | 100 |
| Doctors | 20 |
| Appointments | 200 |
| Prescriptions | 150 |
| Billing | 150 |
| Payments | 150 |
| Departments | 5 |
| Lab Tests | 100 |
| Admissions | 50 |
| Staff | 30 |
| **Total** | **600** |

Initial validation results: 600 valid records and 0 rejected records.

## 10. Expected Outcome

CarePoint demonstrates an end-to-end healthcare data processing workflow, from synthetic data generation and ingestion to warehouse consolidation, analytics and dashboard visualization.

**Note:** This project uses synthetic data and is intended for educational and demonstration purposes.
=======
# CarePoint-Healthcare-Analytics
Healthcare Data Engineering and Analytics Platform using Python, Pandas and Streamlit.  
>>>>>>> origin/main
