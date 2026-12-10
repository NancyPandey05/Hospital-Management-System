# Hospital Management System

A Python-based desktop Hospital Management System developed
to simplify hospital operations through a centralized and
user-friendly interface.

## Academic Information

- Subject: BBAT104 - Fundamentals of TQM
- Academic Session: 2026-27
- Quality Goal: Q03 - Improve Usability
- Course: Bachelor of Computer Applications (BCA)

## Project Overview

The Hospital Management System helps manage patient records,
doctors, appointments, hospital beds, admissions, discharges,
billing and medical records.

The application focuses on improving usability, reducing
manual work and simplifying hospital management operations.

## Core Modules

1. Dashboard
2. Patient Management
3. Doctor Management
4. Appointment Management
5. Admission and Discharge
6. Billing Management
7. Medical Records
8. Hospital Activity Calendar
9. Application Settings

## TQM Quality Features

The project implements five features under the assigned
quality goal Q03 - Improve Usability.

| Feature | Description |
|---|---|
| Dark Mode | Light, Dark and System appearance modes |
| Custom Themes | Blue, Green and Purple colour themes |
| Dashboard Overview | Centralized hospital statistics |
| Search and Filters | Quick searching and record filtering |
| Calendar | Appointment, admission and discharge tracking |

## Additional Features

- Patient and doctor record management
- Appointment conflict prevention
- Hospital bed availability tracking
- Automatic bed allocation and release
- OPD and IPD billing
- Automatic bill calculation
- Partial and full payment management
- Automatic outstanding payment amount
- Payment transaction history
- PDF invoice generation and download
- Invoice print preview
- Patient medical history
- Input validation
- Persistent application settings
- SQLite database integration

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| CustomTkinter | Graphical user interface |
| Tkinter | UI components |
| SQLite | Database management |
| Matplotlib | Data visualization support |
| ReportLab | PDF invoice generation |
| Git and GitHub | Version control |

## Project Structure

    BBAT104_TQM_Hospital_Management/
    |
    |-- services/
    |-- ui/
    |-- tests/
    |-- assets/
    |-- docs/
    |-- main.py
    |-- config.py
    |-- database.py
    |-- billing_migration.py
    |-- requirements.txt
    |-- .gitignore
    |-- README.md

## Installation and Setup

### Prerequisites

- Python 3.14
- Git
- Windows operating system recommended

### Create Virtual Environment

    python -m venv .venv

### Activate Virtual Environment

    .\.venv\Scripts\Activate.ps1

### Install Dependencies

    python -m pip install -r requirements.txt

### Run Application

    python main.py

The application initializes its local database on startup.

## Data Privacy

The local database, patient records, backups, generated
invoices and virtual environment are excluded from version
control using the .gitignore file.

## Project Status

- Core Development: Completed
- TQM Quality Features: Implemented
- Basic Functional Testing: Performed
- Comprehensive Testing: Pending

## Learning Outcomes

- Python desktop application development
- Database design and management
- Modular software architecture
- CRUD operations
- User interface development
- Software testing and validation
- Total Quality Management principles
- Git and GitHub version control

## Disclaimer

This application was developed as an academic project
for educational purposes. It is not intended for
production-level clinical use.
## TQM Documentation and Quality Analysis

| Document | Link |
|---|---|
| SRS | [View](docs/SRS.md) |
| System Architecture | [View](docs/System_Architecture.md) |
| CTQ Parameters | [View](docs/CTQ_Parameters.md) |
| CTQ Measurement | [View](docs/CTQ_Measurement_Report.md) |
| SIPOC | [View](docs/SIPOC_Diagram.md) |
| FMEA | [View](docs/FMEA_Matrix.md) |
| FMEA Reassessment | [View](docs/FMEA_Reassessment.md) |
| Checksheet | [View](docs/Checksheet.csv) |
| Defect Log | [View](docs/Defect_Log.csv) |
| PDCA | [View](docs/PDCA_Cycle.md) |
| Poka-Yoke | [View](docs/Poka_Yoke.md) |
| Kaizen | [View](docs/Kaizen.md) |
| Test Summary | [View](docs/Test_Summary.md) |
| Quality Audit | [View](docs/Quality_Audit_Report.md) |
| Pareto Analysis | [View](docs/Pareto_Analysis_Report.md) |
| User Manual | [View](docs/User_Manual.md) |
| Installation Guide | [View](docs/Installation_Guide.md) |
| Viva Guide | [View](docs/Viva_Guide.md) |

## Statistical Quality Control Charts

### Pareto Chart

![Pareto Chart](docs/diagrams/Pareto_Chart.png)

### Fishbone Diagram

![Fishbone Diagram](docs/diagrams/Fishbone_Diagram.png)

