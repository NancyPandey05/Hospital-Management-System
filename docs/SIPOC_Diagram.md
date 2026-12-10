# SIPOC Diagram – Hospital Management System

## Project Information

- Project: Hospital Management System
- Subject: BBAT104 - Fundamentals of TQM
- Quality Goal: Q03 - Improve Usability
- Application Version: 1.0.0

## 1. Introduction

SIPOC stands for Supplier, Input, Process,
Output and Customer.

It is a Total Quality Management tool used to
understand and represent the major components
of a process.

The SIPOC diagram helps identify process
requirements, stakeholders and expected outcomes.

## 2. SIPOC Diagram

```mermaid
flowchart LR
    S["SUPPLIER<br/>Patients<br/>Doctors<br/>Hospital Staff"]
    I["INPUT<br/>Patient Details<br/>Doctor Details<br/>Appointment Details<br/>Billing Information"]
    P["PROCESS<br/>Registration<br/>Appointments<br/>Admission and Discharge<br/>Billing<br/>Record Management"]
    O["OUTPUT<br/>Patient Records<br/>Appointment Records<br/>Medical Records<br/>Invoices<br/>Dashboard Information"]
    C["CUSTOMER<br/>Patients<br/>Doctors<br/>Reception Staff<br/>Hospital Administration"]

    S --> I --> P --> O --> C
```

## 3. SIPOC Analysis Table

| Supplier | Input | Process | Output | Customer |
|---|---|---|---|---|
| Patient | Personal information | Patient registration | Patient record | Patient and reception staff |
| Doctor | Doctor information | Doctor registration | Doctor record | Hospital administration |
| Patient and reception staff | Appointment details | Appointment scheduling | Appointment record | Patient and doctor |
| Hospital staff | Patient and bed details | Admission management | Admission record | Hospital staff |
| Hospital staff | Discharge information | Discharge management | Discharge record | Patient |
| Billing staff | Treatment and payment information | Billing and payment processing | Invoice and payment record | Patient and billing staff |
| Doctor or hospital staff | Diagnosis and treatment details | Medical record management | Medical history | Doctor and authorized staff |
| Application database | Existing hospital records | Dashboard data processing | Dashboard overview | Hospital administration |
| Hospital staff | Hospital activity information | Calendar management | Scheduled activities | Hospital staff |
| Application user | Appearance preferences | Theme and appearance configuration | Customized interface | Application user |

## 4. High-Level Process Flow

```mermaid
flowchart TD
    A[Start Application] --> B[Dashboard Overview]
    B --> C[Select Required Module]
    C --> D[Enter or Search Information]
    D --> E{Input Valid?}

    E -->|No| F[Display Validation Message]
    F --> D

    E -->|Yes| G[Process Required Operation]
    G --> H[(SQLite Database)]
    H --> I[Display Updated Information]
    I --> J[Continue or Exit]
```

## 5. Q03 Usability Integration

| Quality Feature | Contribution to SIPOC Process |
|---|---|
| Dark Mode | Improves visual comfort during interaction |
| Custom Themes | Allows interface personalization |
| Dashboard Overview | Provides centralized process information |
| Search Filters | Helps retrieve relevant records efficiently |
| Calendar | Organizes scheduled hospital activities |

## 6. Process Boundaries

### Starting Point

The user opens the Hospital Management System
and accesses the required module.

### Ending Point

The system processes the requested operation
and displays or stores the resulting information.

## 7. Expected Benefits

- Better understanding of hospital workflows.
- Identification of process inputs and outputs.
- Improved process organization.
- Easier identification of process risks.
- Improved user experience.
- Support for continuous quality improvement.
- Foundation for FMEA and risk analysis.

## 8. Conclusion

The SIPOC analysis provides a structured
overview of the Hospital Management System.

It supports the assigned quality goal
Q03 - Improve Usability by identifying
important processes, stakeholders and
expected outcomes.