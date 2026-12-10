# Critical to Quality (CTQ) Parameters

## Hospital Management System

- Subject: BBAT104 - Fundamentals of TQM
- Quality Goal: Q03 - Improve Usability
- Application Version: 1.0.0

## 1. Introduction

Critical to Quality (CTQ) parameters are measurable
characteristics of a product or service that are
important for meeting customer requirements.

In the Hospital Management System, CTQ parameters
are used to define and evaluate software usability,
reliability and user satisfaction.

## 2. Customer Requirements

The intended users require:

- Easy navigation
- Comfortable visual appearance
- Quick access to hospital information
- Efficient record searching
- Organized hospital activities
- Accurate information
- Error-free data entry
- Reliable data storage

## 3. CTQ Tree

```mermaid
flowchart TD
    A[Customer Requirement: Improve Usability]
    A --> B[Visual Comfort]
    A --> C[Information Accessibility]
    A --> D[Activity Management]

    B --> E[Dark Mode]
    B --> F[Custom Themes]

    C --> G[Dashboard Overview]
    C --> H[Search and Filters]

    D --> I[Calendar]

    E --> J[Successful Appearance Switching]
    F --> K[Three Selectable Colour Themes]
    G --> L[Correct Dashboard Statistics]
    H --> M[Accurate Search Results]
    I --> N[Correct Activity and Date Display]
```

## 4. Mandatory CTQ Parameters

| CTQ ID | Quality Feature | Measurement | Acceptance Target |
|---|---|---|---|
| CTQ-01 | Dark Mode | Appearance switching | Successful Light and Dark Mode switching |
| CTQ-02 | Custom Themes | Available colour themes | Blue, Green and Purple themes |
| CTQ-03 | Dashboard Overview | Accuracy of statistics | Dashboard values match database records |
| CTQ-04 | Search Filters | Search result accuracy | Correct results for all defined test cases |
| CTQ-05 | Calendar | Date and event accuracy | Correct dates and hospital activities |

## 5. Additional CTQ Parameters

| CTQ ID | Parameter | Acceptance Target |
|---|---|---|
| CTQ-06 | Navigation | All main modules accessible |
| CTQ-07 | Data Validation | Invalid inputs rejected |
| CTQ-08 | Billing Accuracy | Calculated amounts match expected results |
| CTQ-09 | Data Persistence | Saved records remain after restart |
| CTQ-10 | Application Launch | Application opens without errors |
| CTQ-11 | Settings Persistence | Selected preferences remain after restart |
| CTQ-12 | Invoice Generation | Valid invoices generated successfully |

## 6. Proposed Measurement Methods

### Search Accuracy

Search Accuracy (%) =
(Correct Search Results / Total Search Test Cases) x 100

### Functional Test Pass Rate

Pass Rate (%) =
(Passed Test Cases / Total Executed Test Cases) x 100

### Defect Rate

Defect Rate (%) =
(Failed Test Cases / Total Executed Test Cases) x 100

### Q03 Feature Coverage

Feature Coverage (%) =
(Implemented Q03 Features / Required Q03 Features) x 100

## 7. Current Q03 Feature Coverage

| Feature | Implementation Status |
|---|---|
| Dark Mode | Implemented |
| Custom Themes | Implemented |
| Dashboard Overview | Implemented |
| Search Filters | Implemented |
| Calendar | Implemented |

Required Features = 5

Implemented Features = 5

Feature Coverage = (5 / 5) x 100

Feature Coverage = 100%

This represents implementation coverage, not a
verified 100% functional test pass rate.

## 8. Quality Verification Plan

- Test all five mandatory Q03 features.
- Compare dashboard statistics with database records.
- Verify valid and invalid search operations.
- Check calendar dates and hospital activities.
- Verify application settings after restart.
- Record test results in the quality checksheet.
- Document identified defects in the defect log.
- Apply corrective actions when required.

## 9. Expected Quality Benefits

- Improved user experience
- Reduced navigation complexity
- Better visual accessibility
- Faster information retrieval
- Reduced manual errors
- Improved software reliability

## 10. Conclusion

The CTQ parameters provide a structured foundation
for evaluating the Hospital Management System.

These parameters support the assigned quality goal
Q03 - Improve Usability and help measure continuous
improvement through software testing and TQM tools.