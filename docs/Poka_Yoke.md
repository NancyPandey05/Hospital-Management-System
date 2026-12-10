# Poka-Yoke (Error Prevention)

## Hospital Management System

- Subject: BBAT104 - Fundamentals of TQM
- Quality Goal: Q03 - Improve Usability
- Application Version: 1.0.0

## 1. Introduction

Poka-Yoke is a Japanese quality management
technique used to prevent human errors and
reduce defects in a process.

In software development, Poka-Yoke is applied
through input validation, restrictions,
confirmation messages and preventive controls.

## 2. Objectives

- Prevent invalid data entry.
- Reduce manual calculation errors.
- Maintain data consistency.
- Prevent incorrect hospital operations.
- Improve application usability.
- Reduce software defects.
- Improve user confidence.

## 3. Error Prevention Process

```mermaid
flowchart TD
    A[User Enters Data] --> B[Input Validation]
    B --> C{Is Input Valid?}
    C -->|No| D[Display Error Message]
    D --> A
    C -->|Yes| E[Process Operation]
    E --> F[Save to Database]
    F --> G[Display Result]
```

## 4. Poka-Yoke Controls

The following controls are identified for
implementation review and quality verification.

| ID | Module | Potential Error | Preventive Control |
|---|---|---|---|
| PY01 | Patient Management | Empty mandatory fields | Required field validation |
| PY02 | Patient Management | Invalid patient information | Input validation |
| PY03 | Doctor Management | Invalid consultation fee | Numeric value validation |
| PY04 | Appointments | Conflicting appointments | Appointment availability check |
| PY05 | Admission | Allocation of occupied bed | Bed availability validation |
| PY06 | Admission | Duplicate active admission | Active admission verification |
| PY07 | Discharge | Incorrect discharge operation | Admission status verification |
| PY08 | Billing | Manual calculation mistake | Automatic bill calculation |
| PY09 | Billing | Incorrect discount amount | Discount validation |
| PY10 | Payments | Excessive payment | Outstanding balance validation |
| PY11 | Payments | Negative payment | Positive amount validation |
| PY12 | Payments | Zero payment | Minimum payment validation |
| PY13 | Medical Records | Incorrect patient selection | Patient record verification |
| PY14 | Database | Loss of stored information | Persistent SQLite storage and backup |
| PY15 | Settings | Incorrect appearance configuration | Predefined appearance and theme options |

## 5. Practical Example - Billing

Consider a hospital bill with the following values:

Total Bill Amount = Rs. 5000

Amount Paid = Rs. 2000

Outstanding Balance = Rs. 3000

If the user attempts to pay Rs. 4000,
the system should reject the transaction
because the payment exceeds the outstanding
balance.

This preventive control helps avoid
financial inconsistencies.

## 6. Practical Example - Bed Allocation

If a hospital bed is already occupied,
the system should prevent another patient
from being allocated to the same bed.

This reduces incorrect bed assignments
and improves hospital record accuracy.

## 7. Practical Example - Automatic Calculation

Automatic billing calculations reduce
the possibility of manual calculation errors.

Outstanding Balance = Net Bill Amount - Amount Paid

This improves billing accuracy and
simplifies user operations.

## 8. Q03 Usability Contribution

| Feature | Error Prevention Contribution |
|---|---|
| Dark Mode | Supports comfortable visual interaction |
| Custom Themes | Provides predefined appearance options |
| Dashboard Overview | Provides centralized information |
| Search Filters | Helps users locate relevant records |
| Calendar | Helps reduce scheduling confusion |

These usability features support error reduction,
but they are not all direct mistake-proofing controls.

## 9. Verification Plan

| Test | Expected Result |
|---|---|
| Submit empty mandatory fields | Input rejected |
| Enter invalid payment amount | Payment rejected |
| Attempt excessive payment | Transaction rejected |
| Attempt conflicting appointment | Conflict prevented |
| Allocate an occupied bed | Allocation rejected |
| Generate a hospital bill | Correct amount calculated |
| Restart application | Saved information retained |

Actual test results will be recorded
in the project quality checksheet.

## 10. Expected Benefits

- Reduced human errors.
- Improved billing accuracy.
- Improved data consistency.
- Better user experience.
- Reduced operational mistakes.
- Improved software reliability.
- Improved hospital workflow management.

## 11. Assessment Limitations

The listed controls represent implemented
or intended preventive mechanisms.

Complete verification of every control
requires execution of the corresponding
software test cases.

Database backups are recovery mechanisms
rather than direct input-error prevention controls.

## 12. Conclusion

Poka-Yoke supports the Hospital Management
System by reducing opportunities for errors
and improving the usability and reliability
of hospital management operations.

It demonstrates the practical application
of error prevention under Total Quality
Management and Quality Goal Q03.