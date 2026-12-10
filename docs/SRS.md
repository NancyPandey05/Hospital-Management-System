# Software Requirements Specification (SRS)

## Hospital Management System

| Project Information | Details |
|---|---|
| Project Name | Hospital Management System |
| Subject | BBAT104 – Fundamentals of TQM |
| Academic Session | 2026–27 |
| Quality Goal | Q03 – Improve Usability |
| Application Version | 1.0.0 |
| Application Type | Windows Desktop Application |

## 1. Introduction

The Hospital Management System is a Python-based desktop application designed to simplify hospital administrative operations through a centralized and user-friendly interface.

The system focuses on improving software usability by implementing the five features assigned under Quality Goal Q03.

## 2. Purpose

The purpose of this system is to reduce manual administrative work, organize hospital records, improve data accessibility and provide a convenient user experience.

## 3. Project Objectives

- Simplify hospital record management.
- Improve application usability.
- Reduce manual data-entry errors.
- Provide quick access to hospital information.
- Maintain persistent records using SQLite.
- Apply Total Quality Management principles.
- Support efficient hospital administrative operations.

## 4. Project Scope

The application includes the following modules:

1. Dashboard Overview
2. Patient Management
3. Doctor Management
4. Appointment Management
5. Admission and Discharge Management
6. Billing and Payment Management
7. Medical Records
8. Hospital Calendar
9. Application Settings

## 5. Intended Users

- Hospital administrators
- Reception staff
- Billing staff
- Authorized hospital personnel

These are intended user groups. Separate authenticated user roles are outside the current implementation scope.

## 6. Functional Requirements

| ID | Requirement |
|---|---|
| FR-01 | The system shall provide a dashboard overview. |
| FR-02 | The system shall support patient record management. |
| FR-03 | The system shall support doctor record management. |
| FR-04 | The system shall support appointment scheduling and management. |
| FR-05 | The system shall support patient admission and discharge. |
| FR-06 | The system shall support hospital bed allocation management. |
| FR-07 | The system shall support OPD and IPD billing. |
| FR-08 | The system shall calculate bill amounts and outstanding balances. |
| FR-09 | The system shall support partial and full payments. |
| FR-10 | The system shall maintain payment transaction history. |
| FR-11 | The system shall support PDF invoice generation. |
| FR-12 | The system shall support medical record management. |
| FR-13 | The system shall display hospital activities through a calendar. |
| FR-14 | The system shall provide configurable appearance settings. |
| FR-15 | The system shall store application records in SQLite. |
| FR-16 | The system shall validate user inputs. |
| FR-17 | The system shall support search and filtering operations. |
| FR-18 | The system shall support direct Windows executable launch. |

## 7. Assigned Quality Goal – Q03 Improve Usability

The following five mandatory usability features are included:

| ID | Feature | Description |
|---|---|---|
| Q03-01 | Dark Mode | Provides an alternative dark appearance for user comfort. |
| Q03-02 | Custom Themes | Allows users to select different application colour themes. |
| Q03-03 | Dashboard Overview | Displays important hospital information in a centralized interface. |
| Q03-04 | Search Filters | Helps users locate relevant records efficiently. |
| Q03-05 | Calendar | Displays and organizes hospital-related activities. |

## 8. Non-Functional Requirements

### 8.1 Usability

The application should provide clear navigation, readable interfaces, consistent layouts and understandable controls.

### 8.2 Performance

Common operations should respond within an acceptable time under normal academic demonstration workloads.

### 8.3 Reliability

The system should maintain data consistency and prevent invalid operations through appropriate validation.

### 8.4 Maintainability

The source code should follow a modular structure separating user interfaces, business logic and database operations.

### 8.5 Data Persistence

Records and supported application preferences should remain available after restarting the application.

### 8.6 Portability

The application should support execution on compatible Windows computers through Python or a packaged executable.

### 8.7 Data Protection

Private database files and sensitive records should not be included in the public GitHub repository.

## 9. Hardware Requirements

Recommended academic demonstration environment:

- Processor: Intel Core i3 or equivalent
- RAM: 4 GB or higher
- Storage: 1 GB available space
- Display: 1366 × 768 resolution or higher

These are recommended requirements rather than benchmark-verified minimum specifications.

## 10. Software Requirements

| Technology | Purpose |
|---|---|
| Python 3.x | Application development |
| CustomTkinter | Graphical user interface |
| Tkinter | Desktop interface components |
| SQLite3 | Database management |
| Matplotlib | Data visualization and planned SQC analysis |
| ReportLab | PDF invoice generation |
| Pillow | Image and icon processing |
| PyInstaller | Windows executable packaging |
| Visual Studio Code | Development environment |
| Git | Version control |
| GitHub | Source code hosting |

## 11. System Architecture

The application follows a modular desktop architecture:

User Interface → Service Layer → Database Layer → SQLite Database

- The user interface handles user interaction.
- The service layer processes business operations.
- The database layer manages record storage and retrieval.
- SQLite provides persistent local storage.

## 12. TQM Principles

The project incorporates or plans to document the following TQM principles:

- Customer Focus
- Continuous Improvement (Kaizen)
- Process-Centric Approach
- Fact-Based Decision Making
- Error Prevention (Poka-Yoke)

Supporting quality analysis will include CTQ, SIPOC, FMEA, RPN, Checksheet, Pareto Analysis, Fishbone Diagram and PDCA.

## 13. System Limitations

- The application is primarily designed for local desktop operation.
- Cloud database synchronization is outside the current scope.
- Online payment gateway integration is not included.
- Separate role-based authentication is not included.
- Comprehensive software testing remains subject to final verification.
- The application is intended for academic demonstration and is not certified for production-level clinical use.

## 14. Acceptance Criteria

The project shall be considered ready for academic submission when:

- Core hospital management operations are demonstrated.
- All five Q03 usability features are functional.
- Database persistence is verified.
- Required TQM documents and SQC tools are completed.
- Software defects and test results are documented.
- The GitHub repository satisfies the prescribed naming and commit requirements.
- Setup instructions and user documentation are available.
- The application is ready for live demonstration and viva.

## 15. Conclusion

The Hospital Management System aims to provide an organized and user-friendly solution for hospital administrative operations while demonstrating the practical application of Total Quality Management principles, particularly Q03 – Improve Usability.