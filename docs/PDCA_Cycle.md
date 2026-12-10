# PDCA Cycle – Hospital Management System

## Project Information

- Project: Hospital Management System
- Subject: BBAT104 - Fundamentals of TQM
- Quality Goal: Q03 - Improve Usability
- Application Version: 1.0.0

## 1. Introduction

PDCA stands for Plan, Do, Check and Act.

It is a continuous improvement technique used
in Total Quality Management to improve processes,
reduce defects and enhance software quality.

## 2. PDCA Cycle Diagram

```mermaid
flowchart LR
    A["PLAN<br/>Identify Requirements and Risks"]
    B["DO<br/>Develop and Implement Features"]
    C["CHECK<br/>Test and Analyze Results"]
    D["ACT<br/>Apply Corrective Improvements"]

    A --> B --> C --> D --> A
```

## 3. PLAN – Planning Phase

### Objectives

- Identify hospital management requirements.
- Define the assigned quality goal Q03.
- Improve software usability.
- Identify potential software risks.
- Establish measurable quality parameters.

### Planning Activities

- Software Requirements Specification
- System Architecture Design
- CTQ Parameters
- SIPOC Process Mapping
- FMEA and RPN Analysis
- Software Testing Plan

### Expected Outcome

A structured development and quality
improvement plan.

## 4. DO – Implementation Phase

### Core Application Development

- Patient Management
- Doctor Management
- Appointment Management
- Admission and Discharge
- Billing and Payment Management
- Medical Records
- SQLite Database Integration

### Q03 Feature Implementation

- Dark Mode
- Custom Themes
- Dashboard Overview
- Search and Filters
- Calendar

### Additional Improvements

- PDF Invoice Generation
- Payment Transaction History
- Windows Executable Application
- Desktop Shortcut
- Application Icon

### Expected Outcome

A functional and user-friendly hospital
management application.

## 5. CHECK – Quality Verification Phase

The following quality tools are used to
evaluate software performance and usability:

| Quality Tool | Purpose |
|---|---|
| CTQ Parameters | Define quality acceptance targets |
| Checksheet | Record software testing results |
| Defect Log | Record identified software defects |
| Pareto Chart | Analyze recorded defect frequencies |
| Fishbone Diagram | Identify potential root causes |
| FMEA Matrix | Evaluate potential software risks |
| RPN | Prioritize risk mitigation |

### Current Quality Observations

- All five Q03 features have been implemented.
- Custom theme configuration issues were identified.
- Billing amount update issues were identified.
- Preliminary Pareto Analysis was generated.
- Fishbone root cause analysis was generated.
- A checksheet containing 40 test cases was prepared.

Formal execution of the complete checksheet
and collection of measured test results
remain pending.

## 6. ACT – Corrective Improvement Phase

### Improvements Undertaken

| Identified Issue | Corrective Action | Status |
|---|---|---|
| Selected custom theme not applied | Improved theme configuration handling | User confirmed |
| Billing amount update issue | Improved automatic payment and balance calculations | User confirmed |
| Manual application launch | Created a Windows executable and desktop shortcut | User confirmed |
| Potential database persistence issue during packaging | Updated executable path configuration and created database backup | Basic verification confirmed |

### Future Improvement Actions

- Execute the complete quality checksheet.
- Record newly identified defects.
- Verify corrective actions through regression testing.
- Update Pareto Analysis using actual defect records.
- Reassess FMEA ratings using testing evidence.
- Improve documentation based on feedback.

## 7. Practical PDCA Example – Custom Themes

| Stage | Activity |
|---|---|
| Plan | Provide multiple colour themes to improve usability |
| Do | Implement Blue, Green and Purple themes |
| Check | Identify that selected themes were not applied correctly |
| Act | Improve theme configuration and preference handling |

The correction was user-confirmed during
development. Formal regression testing is
included in the quality checksheet.

## 8. Practical PDCA Example – Billing

| Stage | Activity |
|---|---|
| Plan | Improve billing accuracy and ease of use |
| Do | Implement billing and payment calculation |
| Check | Identify automatic amount update issues |
| Act | Improve payment and outstanding balance calculation |

Further boundary-value testing is planned
to verify zero, negative and excessive payments.

## 9. Continuous Improvement (Kaizen)

The PDCA cycle is a repeating process.

Future improvements should be based on:

- Actual testing results
- User feedback
- Recorded software defects
- Risk assessment
- Measurable quality indicators
- Verified corrective actions

## 10. Expected Benefits

- Improved software usability
- Reduced software defects
- Improved data accuracy
- Better user experience
- Improved reliability
- Systematic quality management
- Continuous software improvement

## 11. Assessment Limitations

This document describes development activities,
previously discussed defects and user-confirmed
improvements.

Complete quantitative before-and-after results
have not yet been established.

Final quality conclusions will be based on
recorded testing evidence.

## 12. Conclusion

The PDCA cycle provides a systematic approach
for continuous improvement of the Hospital
Management System.

It supports Q03 - Improve Usability and
demonstrates the practical application of
Total Quality Management principles.