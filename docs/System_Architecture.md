# System Architecture – Hospital Management System

## Project Information

- Subject: BBAT104 – Fundamentals of TQM
- Quality Goal: Q03 – Improve Usability
- Application Version: 1.0.0
- Architecture Type: Layered Desktop Application

## 1. System Architecture Flowchart

```mermaid
flowchart TD
    A[Hospital Staff] --> B[Hospital Management System]
    B --> C[CustomTkinter User Interface]

    C --> D[Dashboard]
    C --> E[Patient Management]
    C --> F[Doctor Management]
    C --> G[Appointment Management]
    C --> H[Admission and Discharge]
    C --> I[Billing and Payments]
    C --> J[Medical Records]
    C --> K[Calendar]
    C --> L[Settings]

    D --> M[Application Service and Data Access Layer]
    E --> M
    F --> M
    G --> M
    H --> M
    I --> M
    J --> M
    K --> M
    L --> M

    M --> N[Input Validation and Business Logic]
    N --> O[Database Layer]
    O --> P[(SQLite Database)]

    I --> Q[ReportLab PDF Invoice]
    L --> R[Dark Mode and Custom Themes]
```

## 2. Architecture Layers

### Presentation Layer

Technology: Python, Tkinter and CustomTkinter.

Responsibilities:

- Display graphical user interfaces.
- Accept user input.
- Provide navigation between modules.
- Display dashboard information.
- Support search and filters.
- Support dark mode and custom themes.

### Business Logic Layer

Technology: Python.

Responsibilities:

- Process application operations.
- Validate user input.
- Manage hospital workflows.
- Calculate billing amounts.
- Manage payments and appointments.
- Prevent invalid operations.

### Database Layer

Technology: SQLite3.

Responsibilities:

- Store hospital records.
- Retrieve existing records.
- Update and delete records.
- Maintain data persistence.
- Support database transactions.

### Report Generation Layer

Technology: ReportLab.

Responsibilities:

- Generate PDF invoices.
- Support invoice preview and download.
- Provide invoice printing support.

## 3. Project File Structure

| File or Folder | Responsibility |
|---|---|
| main.py | Application entry point |
| config.py | Application configuration |
| database.py | Database initialization and connectivity |
| ui/ | Graphical user interfaces |
| services/ | Business logic and operations |
| data/ | Local SQLite database |
| assets/ | Application resources and icon |
| tests/ | Software testing |
| docs/ | Academic and TQM documentation |
| quality_analysis/ | Planned quality analysis tools |

## 4. Q03 Quality Feature Integration

| Feature | Architecture Component |
|---|---|
| Dark Mode | Presentation Layer |
| Custom Themes | Presentation and Settings Layer |
| Dashboard Overview | Presentation and Data Access Layer |
| Search Filters | Presentation and Business Logic Layer |
| Calendar | Presentation and Calendar Service |

## 5. System Benefits

- Modular software structure.
- Improved application usability.
- Easier maintenance.
- Persistent data storage.
- Reduced input errors.
- Separation of application responsibilities.

## 6. Conclusion

The layered architecture of the Hospital Management
System supports organized development, maintainability
and improved usability under Quality Goal Q03.