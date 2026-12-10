# FMEA Risk Reassessment

## Hospital Management System

- Subject: BBAT104 - Fundamentals of TQM
- Quality Goal: Q03 - Improve Usability

## Testing Evidence

| Parameter | Result |
|---|---:|
| Total Test Cases | 40 |
| Passed | 40 |
| Failed | 0 |
| Pending | 0 |

## Risk Control Review

| Risk | Preventive Control | Test References |
|---|---|---|
| Dark Mode failure | Appearance switching | TC001-TC002 |
| Theme configuration failure | Theme selection and persistence | TC003-TC006 |
| Incorrect dashboard statistics | Database comparison | TC007-TC009 |
| Incorrect search results | Search validation | TC010-TC012 |
| Incorrect calendar activity | Date and activity verification | TC013-TC016 |
| Invalid patient information | Input validation | TC017-TC019 |
| Appointment conflicts | Availability checks | TC021-TC022 |
| Incorrect bed allocation | Bed availability validation | TC023-TC025 |
| Incorrect billing | Automatic calculation | TC026-TC028 |
| Invalid payments | Payment validation | TC029-TC034 |
| PDF generation failure | Invoice generation testing | TC035 |
| Incorrect medical records | Record verification | TC036-TC037 |
| Database data loss | Backups and persistence testing | TC038 |
| Application launch failure | Windows EXE testing | TC039 |

## Risk Reassessment Method

Initial RPN values are documented in FMEA_Matrix.md.

Risk Priority Number = Severity x Occurrence x Detection

Successful functional tests provide evidence that
the corresponding controls worked under tested conditions.

Occurrence and detection ratings require further
supporting evidence before numerical reductions
can be justified.

Therefore, initial RPN values are retained rather
than claiming unsupported risk reductions.

## Conclusion

The project uses testing, validation, backups
and preventive controls to manage identified risks.

Continued monitoring and regression testing
are recommended.
