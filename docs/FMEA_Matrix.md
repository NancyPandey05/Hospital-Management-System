# FMEA Matrix – Hospital Management System

## Project Information

- Project: Hospital Management System
- Subject: BBAT104 - Fundamentals of TQM
- Quality Goal: Q03 - Improve Usability
- Application Version: 1.0.0

## 1. Introduction

Failure Mode and Effects Analysis (FMEA) is a
Total Quality Management technique used to identify
potential failures, their causes, their effects
and possible corrective actions.

FMEA helps improve software quality by identifying
and prioritizing risks before they cause major problems.

## 2. Objectives

- Identify potential software failures.
- Understand the causes and effects of failures.
- Calculate Risk Priority Numbers.
- Prioritize corrective actions.
- Improve software usability and reliability.
- Support continuous quality improvement.

## 3. FMEA Rating Scale

| Rating | Severity | Occurrence | Detection Difficulty |
|---|---|---|---|
| 1-2 | Very Low | Very Rare | Very Easy |
| 3-4 | Low | Unlikely | Easy |
| 5-6 | Moderate | Occasional | Moderate |
| 7-8 | High | Frequent | Difficult |
| 9-10 | Very High | Very Frequent | Very Difficult |

## 4. Risk Priority Number

RPN = Severity x Occurrence x Detection

Minimum RPN = 1

Maximum RPN = 1000

## 5. FMEA Matrix

| ID | Module | Potential Failure | Possible Cause | Effect | S | O | D | RPN |
|---|---|---|---|---|---:|---:|---:|---:|---:|
| F01 | Dark Mode | Appearance does not switch | Incorrect appearance configuration | Poor visual usability | 5 | 4 | 3 | 60 |
| F02 | Custom Themes | Selected theme not applied | Incorrect theme handling | Poor customization | 5 | 5 | 3 | 75 |
| F03 | Dashboard | Incorrect statistics | Incorrect database query | Misleading information | 8 | 4 | 5 | 160 |
| F04 | Search Filters | Incorrect search results | Incorrect filter logic | Difficulty finding records | 6 | 5 | 4 | 120 |
| F05 | Calendar | Incorrect event or date | Date handling error | Scheduling confusion | 7 | 4 | 5 | 140 |
| F06 | Patient Management | Invalid patient details | Insufficient validation | Incorrect records | 7 | 4 | 4 | 112 |
| F07 | Appointments | Duplicate appointment | Scheduling conflict | Appointment overlap | 8 | 4 | 4 | 128 |
| F08 | Admission | Incorrect bed allocation | Bed availability error | Incorrect bed assignment | 9 | 3 | 5 | 135 |
| F09 | Billing | Incorrect bill calculation | Calculation error | Financial discrepancy | 9 | 4 | 5 | 180 |
| F10 | Payments | Payment exceeds outstanding amount | Insufficient validation | Financial inconsistency | 8 | 3 | 4 | 96 |
| F11 | Medical Records | Incorrect patient association | Record selection error | Incorrect medical history | 10 | 3 | 5 | 150 |
| F12 | Database | Data loss | Storage or database failure | Loss of hospital records | 10 | 3 | 6 | 180 |
| F13 | Settings | Preferences not saved | Persistence failure | Repeated configuration | 4 | 4 | 3 | 48 |
| F14 | Invoice | PDF generation failure | Export or file path error | Invoice unavailable | 6 | 4 | 3 | 72 |
| F15 | Windows EXE | Application fails to launch | Packaging dependency error | Application unavailable | 8 | 3 | 3 | 72 |

## 6. Risk Priority Classification

The following thresholds are adopted for this
academic project.

| RPN Range | Risk Priority |
|---|---|
| 1-49 | Low |
| 50-99 | Moderate |
| 100-149 | High |
| 150-1000 | Critical |

These thresholds are project-specific guidelines.
High-severity risks must also be reviewed
regardless of their RPN.

## 7. Prioritized Risk Analysis

| Rank | Failure ID | Potential Failure | RPN | Priority |
|---|---|---|---:|---|
| 1 | F09 | Incorrect bill calculation | 180 | Critical |
| 1 | F12 | Database data loss | 180 | Critical |
| 3 | F03 | Incorrect dashboard statistics | 160 | Critical |
| 4 | F11 | Incorrect patient association | 150 | Critical |
| 5 | F05 | Incorrect calendar event or date | 140 | High |
| 6 | F08 | Incorrect bed allocation | 135 | High |
| 7 | F07 | Duplicate appointment | 128 | High |
| 8 | F04 | Incorrect search results | 120 | High |
| 9 | F06 | Invalid patient details | 112 | High |
| 10 | F10 | Payment exceeds outstanding amount | 96 | Moderate |
| 11 | F02 | Custom theme failure | 75 | Moderate |
| 12 | F14 | PDF generation failure | 72 | Moderate |
| 12 | F15 | Application launch failure | 72 | Moderate |
| 14 | F01 | Dark Mode failure | 60 | Moderate |
| 15 | F13 | Preferences not saved | 48 | Low |

## 8. Recommended Corrective Actions

| ID | Corrective Action |
|---|---|
| F01 | Test Light and Dark Mode switching |
| F02 | Test theme selection and persistence |
| F03 | Compare dashboard values with database records |
| F04 | Test valid, invalid and empty search inputs |
| F05 | Verify dates and calendar events |
| F06 | Verify mandatory field validation |
| F07 | Test appointment conflict prevention |
| F08 | Verify bed availability before allocation |
| F09 | Compare calculated bills with expected amounts |
| F10 | Test zero, negative and excessive payments |
| F11 | Verify patient and medical record association |
| F12 | Maintain backups and test database persistence |
| F13 | Verify settings after application restart |
| F14 | Test PDF generation and export paths |
| F15 | Test Windows executable and required dependencies |

## 9. Q03 Quality Goal Risk Coverage

| Mandatory Feature | FMEA Reference |
|---|---|
| Dark Mode | F01 |
| Custom Themes | F02 |
| Dashboard Overview | F03 |
| Search Filters | F04 |
| Calendar | F05 |

All five assigned Q03 features are included
in the FMEA risk analysis.

## 10. Sample RPN Calculation

Failure: Incorrect dashboard statistics

Severity = 8

Occurrence = 4

Detection = 5

RPN = 8 x 4 x 5

RPN = 160

Risk Priority = Critical

Recommended Action:

Compare dashboard statistics with actual
database records and verify query accuracy.

## 11. Continuous Improvement Plan

1. Identify potential failures.
2. Calculate initial RPN values.
3. Prioritize high-risk failures.
4. Test the recommended preventive controls.
5. Apply corrective actions where required.
6. Reassess risks after verified improvements.
7. Record updated RPN values.
8. Maintain defect and testing records.

## 12. Assessment Limitations

The initial FMEA ratings are proposed engineering
estimates for academic risk assessment.

They do not represent measured failure frequencies
or confirmed software defects.

Corrective actions and revised RPN values will be
evaluated using actual testing evidence.

## 13. Conclusion

FMEA provides a systematic approach to identifying
and reducing potential software risks.

The analysis supports Q03 - Improve Usability
by prioritizing usability, reliability and
data accuracy improvements in the Hospital
Management System.