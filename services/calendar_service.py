from datetime import date
from calendar import monthrange

from database import get_connection


# ==========================================
# MONTH DATE RANGE
# ==========================================

def get_month_date_range(year, month):

    first_day = date(year, month, 1)

    last_day = date(
        year,
        month,
        monthrange(year, month)[1]
    )

    return (
        first_day.isoformat(),
        last_day.isoformat()
    )


# ==========================================
# GET CALENDAR EVENTS
# ==========================================

def get_calendar_events(
    start_date,
    end_date,
    event_type="All"
):

    start = date.fromisoformat(start_date)
    end = date.fromisoformat(end_date)

    if start > end:

        raise ValueError(
            "Start date cannot be after end date."
        )

    valid_types = (
        "All",
        "Appointments",
        "Admissions",
        "Discharges"
    )

    if event_type not in valid_types:

        raise ValueError("Invalid event type.")

    connection = get_connection()

    events = []

    try:

        # ==================================
        # APPOINTMENTS
        # ==================================

        if event_type in (
            "All",
            "Appointments"
        ):

            appointments = connection.execute("""

                SELECT

                    a.appointment_id,
                    a.appointment_date,
                    a.appointment_time,
                    a.reason,
                    a.status,

                    p.full_name AS patient_name,

                    d.full_name AS doctor_name

                FROM appointments a

                JOIN patients p

                    ON a.patient_id = p.patient_id

                JOIN doctors d

                    ON a.doctor_id = d.doctor_id

                WHERE a.appointment_date
                    BETWEEN ? AND ?

                ORDER BY

                    a.appointment_date,
                    a.appointment_time

            """, (

                start.isoformat(),
                end.isoformat()

            )).fetchall()

            for row in appointments:

                events.append({

                    "event_id": (
                        f"APT-{row['appointment_id']:04d}"
                    ),

                    "event_type": "Appointment",

                    "event_date": row[
                        "appointment_date"
                    ],

                    "event_time": row[
                        "appointment_time"
                    ],

                    "patient_name": row[
                        "patient_name"
                    ],

                    "doctor_name": row[
                        "doctor_name"
                    ],

                    "description": (
                        row["reason"] or ""
                    ),

                    "status": row["status"],

                    "bed_number": "N/A"

                })

        # ==================================
        # ADMISSIONS
        # ==================================

        if event_type in (
            "All",
            "Admissions"
        ):

            admissions = connection.execute("""

                SELECT

                    a.admission_id,
                    a.admission_date,
                    a.admission_reason,
                    a.status,

                    p.full_name AS patient_name,

                    d.full_name AS doctor_name,

                    b.bed_number

                FROM admissions a

                JOIN patients p

                    ON a.patient_id = p.patient_id

                JOIN doctors d

                    ON a.doctor_id = d.doctor_id

                JOIN beds b

                    ON a.bed_id = b.bed_id

                WHERE a.admission_date
                    BETWEEN ? AND ?

                ORDER BY a.admission_date

            """, (

                start.isoformat(),
                end.isoformat()

            )).fetchall()

            for row in admissions:

                events.append({

                    "event_id": (
                        f"ADM-{row['admission_id']:04d}"
                    ),

                    "event_type": "Admission",

                    "event_date": row[
                        "admission_date"
                    ],

                    "event_time": "N/A",

                    "patient_name": row[
                        "patient_name"
                    ],

                    "doctor_name": row[
                        "doctor_name"
                    ],

                    "description": (
                        row["admission_reason"] or ""
                    ),

                    "status": row["status"],

                    "bed_number": row[
                        "bed_number"
                    ]

                })

        # ==================================
        # DISCHARGES
        # ==================================

        if event_type in (
            "All",
            "Discharges"
        ):

            discharges = connection.execute("""

                SELECT

                    a.admission_id,
                    a.discharge_date,
                    a.status,

                    p.full_name AS patient_name,

                    d.full_name AS doctor_name,

                    b.bed_number

                FROM admissions a

                JOIN patients p

                    ON a.patient_id = p.patient_id

                JOIN doctors d

                    ON a.doctor_id = d.doctor_id

                JOIN beds b

                    ON a.bed_id = b.bed_id

                WHERE a.discharge_date
                    BETWEEN ? AND ?

                AND a.status = 'Discharged'

                ORDER BY a.discharge_date

            """, (

                start.isoformat(),
                end.isoformat()

            )).fetchall()

            for row in discharges:

                events.append({

                    "event_id": (
                        f"ADM-{row['admission_id']:04d}"
                    ),

                    "event_type": "Discharge",

                    "event_date": row[
                        "discharge_date"
                    ],

                    "event_time": "N/A",

                    "patient_name": row[
                        "patient_name"
                    ],

                    "doctor_name": row[
                        "doctor_name"
                    ],

                    "description": (
                        "Patient discharged"
                    ),

                    "status": row["status"],

                    "bed_number": row[
                        "bed_number"
                    ]

                })

        # ==================================
        # SORT EVENTS
        # ==================================

        events.sort(

            key=lambda event: (

                event["event_date"],

                event["event_time"],

                event["event_type"]

            )

        )

        return events

    finally:

        connection.close()


# ==========================================
# GET MONTHLY EVENTS
# ==========================================

def get_monthly_events(
    year,
    month,
    event_type="All"
):

    start_date, end_date = get_month_date_range(
        year,
        month
    )

    return get_calendar_events(

        start_date,

        end_date,

        event_type

    )


# ==========================================
# GET SELECTED DATE EVENTS
# ==========================================

def get_daily_events(
    selected_date,
    event_type="All"
):

    return get_calendar_events(

        selected_date,

        selected_date,

        event_type

    )


# ==========================================
# GROUP EVENTS BY DATE
# ==========================================

def get_monthly_event_map(year, month):

    events = get_monthly_events(
        year,
        month
    )

    event_map = {}

    for event in events:

        event_date = event["event_date"]

        if event_date not in event_map:

            event_map[event_date] = {

                "appointments": 0,

                "admissions": 0,

                "discharges": 0,

                "total": 0

            }

        if event["event_type"] == "Appointment":

            event_map[event_date][
                "appointments"
            ] += 1

        elif event["event_type"] == "Admission":

            event_map[event_date][
                "admissions"
            ] += 1

        elif event["event_type"] == "Discharge":

            event_map[event_date][
                "discharges"
            ] += 1

        event_map[event_date]["total"] += 1

    return event_map


# ==========================================
# MONTHLY CALENDAR STATISTICS
# ==========================================

def get_calendar_statistics(year, month):

    events = get_monthly_events(
        year,
        month
    )

    statistics = {

        "total_events": len(events),

        "appointments": 0,

        "scheduled_appointments": 0,

        "completed_appointments": 0,

        "cancelled_appointments": 0,

        "admissions": 0,

        "discharges": 0

    }

    for event in events:

        if event["event_type"] == "Appointment":

            statistics["appointments"] += 1

            if event["status"] == "Scheduled":

                statistics[
                    "scheduled_appointments"
                ] += 1

            elif event["status"] == "Completed":

                statistics[
                    "completed_appointments"
                ] += 1

            elif event["status"] == "Cancelled":

                statistics[
                    "cancelled_appointments"
                ] += 1

        elif event["event_type"] == "Admission":

            statistics["admissions"] += 1

        elif event["event_type"] == "Discharge":

            statistics["discharges"] += 1

    return statistics