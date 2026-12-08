import sqlite3

from datetime import datetime, date
from database import get_connection


# ==========================================
# APPOINTMENT VALIDATION
# ==========================================

def validate_appointment(data):

    try:
        patient_id = int(data.get("patient_id"))
        doctor_id = int(data.get("doctor_id"))

        if patient_id <= 0 or doctor_id <= 0:
            raise ValueError

    except (ValueError, TypeError):

        raise ValueError(
            "Select a valid patient and doctor."
        )

    appointment_date = str(
        data.get("appointment_date") or ""
    ).strip()

    appointment_time = str(
        data.get("appointment_time") or ""
    ).strip()

    reason = str(
        data.get("reason") or ""
    ).strip()

    # DATE VALIDATION

    try:

        parsed_date = date.fromisoformat(
            appointment_date
        )

        if parsed_date.isoformat() != appointment_date:
            raise ValueError

    except ValueError:

        raise ValueError(
            "Enter appointment date in YYYY-MM-DD format."
        )

    # TIME VALIDATION

    try:

        parsed_time = datetime.strptime(
            appointment_time,
            "%H:%M"
        ).time()

        appointment_time = parsed_time.strftime(
            "%H:%M"
        )

    except ValueError:

        raise ValueError(
            "Enter appointment time in HH:MM format."
        )

    appointment_datetime = datetime.combine(
        parsed_date,
        parsed_time
    )

    if appointment_datetime <= datetime.now():

        raise ValueError(
            "Appointment must be scheduled in the future."
        )

    if not reason:

        raise ValueError(
            "Enter the reason for the appointment."
        )

    return {
        "patient_id": patient_id,
        "doctor_id": doctor_id,
        "appointment_date": appointment_date,
        "appointment_time": appointment_time,
        "reason": reason
    }


# ==========================================
# CHECK PATIENT AND DOCTOR
# ==========================================

def check_patient_doctor(connection, data):

    patient = connection.execute(
        """
        SELECT patient_id
        FROM patients
        WHERE patient_id = ?
        """,
        (data["patient_id"],)
    ).fetchone()

    if patient is None:

        raise ValueError(
            "Selected patient does not exist."
        )

    doctor = connection.execute(
        """
        SELECT doctor_id, status
        FROM doctors
        WHERE doctor_id = ?
        """,
        (data["doctor_id"],)
    ).fetchone()

    if doctor is None:

        raise ValueError(
            "Selected doctor does not exist."
        )

    if doctor["status"] != "Available":

        raise ValueError(
            "Selected doctor is currently unavailable."
        )


# ==========================================
# CHECK APPOINTMENT CONFLICTS
# ==========================================

def check_appointment_conflict(
    connection,
    data,
    exclude_id=None
):

    query = """
        SELECT appointment_id
        FROM appointments
        WHERE status = 'Scheduled'
        AND appointment_date = ?
        AND appointment_time = ?
        AND (
            doctor_id = ?
            OR patient_id = ?
        )
    """

    parameters = [
        data["appointment_date"],
        data["appointment_time"],
        data["doctor_id"],
        data["patient_id"]
    ]

    if exclude_id is not None:

        query += """
            AND appointment_id != ?
        """

        parameters.append(exclude_id)

    conflict = connection.execute(
        query,
        parameters
    ).fetchone()

    if conflict is not None:

        raise ValueError(
            "The selected doctor or patient already "
            "has an appointment at this time."
        )


# ==========================================
# BOOK NEW APPOINTMENT
# ==========================================

def add_appointment(data):

    data = validate_appointment(data)

    connection = get_connection()

    try:

        connection.execute("BEGIN IMMEDIATE")

        check_patient_doctor(
            connection,
            data
        )

        check_appointment_conflict(
            connection,
            data
        )

        cursor = connection.execute(
            """
            INSERT INTO appointments (
                patient_id,
                doctor_id,
                appointment_date,
                appointment_time,
                reason,
                status
            )
            VALUES (?, ?, ?, ?, ?, 'Scheduled')
            """,
            (
                data["patient_id"],
                data["doctor_id"],
                data["appointment_date"],
                data["appointment_time"],
                data["reason"]
            )
        )

        connection.commit()

        return cursor.lastrowid

    except sqlite3.IntegrityError as error:

        connection.rollback()

        raise ValueError(
            "Appointment conflicts with an existing "
            "record or contains invalid references."
        ) from error

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


# ==========================================
# GET ALL APPOINTMENTS
# ==========================================

def get_all_appointments(
    search="",
    status="All",
    appointment_date=""
):

    connection = get_connection()

    try:

        query = """
            SELECT
                a.appointment_id,
                a.patient_id,
                a.doctor_id,
                a.appointment_date,
                a.appointment_time,
                a.reason,
                a.status,
                a.created_at,

                p.full_name AS patient_name,
                p.phone AS patient_phone,

                d.full_name AS doctor_name,
                d.specialization,
                d.consultation_fee

            FROM appointments a

            INNER JOIN patients p
                ON a.patient_id = p.patient_id

            INNER JOIN doctors d
                ON a.doctor_id = d.doctor_id

            WHERE 1 = 1
        """

        parameters = []

        search = search.strip()

        if search:

            keyword = f"%{search}%"

            query += """
                AND (
                    p.full_name LIKE ?
                    OR d.full_name LIKE ?
                    OR d.specialization LIKE ?
                    OR a.reason LIKE ?
                    OR p.phone LIKE ?
                    OR CAST(a.appointment_id AS TEXT) LIKE ?
                    OR printf(
                        'APT-%04d',
                        a.appointment_id
                    ) LIKE ?
                )
            """

            parameters.extend(
                [keyword] * 7
            )

        if status != "All":

            query += " AND a.status = ?"

            parameters.append(status)

        if appointment_date:

            query += """
                AND a.appointment_date = ?
            """

            parameters.append(
                appointment_date
            )

        query += """
            ORDER BY
                a.appointment_date ASC,
                a.appointment_time ASC,
                a.appointment_id DESC
        """

        rows = connection.execute(
            query,
            parameters
        ).fetchall()

        return [
            dict(row)
            for row in rows
        ]

    finally:

        connection.close()


# ==========================================
# GET SINGLE APPOINTMENT
# ==========================================

def get_appointment(appointment_id):

    connection = get_connection()

    try:

        row = connection.execute(
            """
            SELECT *
            FROM appointments
            WHERE appointment_id = ?
            """,
            (appointment_id,)
        ).fetchone()

        return dict(row) if row else None

    finally:

        connection.close()


# ==========================================
# RESCHEDULE APPOINTMENT
# ==========================================

def update_appointment(
    appointment_id,
    data
):

    data = validate_appointment(data)

    connection = get_connection()

    try:

        connection.execute("BEGIN IMMEDIATE")

        existing = connection.execute(
            """
            SELECT *
            FROM appointments
            WHERE appointment_id = ?
            """,
            (appointment_id,)
        ).fetchone()

        if existing is None:

            raise ValueError(
                "Appointment not found."
            )

        if existing["status"] != "Scheduled":

            raise ValueError(
                "Only scheduled appointments "
                "can be rescheduled."
            )

        check_patient_doctor(
            connection,
            data
        )

        check_appointment_conflict(
            connection,
            data,
            appointment_id
        )

        connection.execute(
            """
            UPDATE appointments

            SET
                patient_id = ?,
                doctor_id = ?,
                appointment_date = ?,
                appointment_time = ?,
                reason = ?

            WHERE appointment_id = ?
            """,
            (
                data["patient_id"],
                data["doctor_id"],
                data["appointment_date"],
                data["appointment_time"],
                data["reason"],
                appointment_id
            )
        )

        connection.commit()

        return True

    except sqlite3.IntegrityError as error:

        connection.rollback()

        raise ValueError(
            "Appointment conflicts with an existing "
            "record or contains invalid references."
        ) from error

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


# ==========================================
# UPDATE APPOINTMENT STATUS
# ==========================================

def update_appointment_status(
    appointment_id,
    status
):

    if status not in [
        "Completed",
        "Cancelled"
    ]:

        raise ValueError(
            "Invalid appointment status."
        )

    connection = get_connection()

    try:

        connection.execute("BEGIN IMMEDIATE")

        row = connection.execute(
            """
            SELECT *
            FROM appointments
            WHERE appointment_id = ?
            """,
            (appointment_id,)
        ).fetchone()

        if row is None:

            raise ValueError(
                "Appointment not found."
            )

        if row["status"] != "Scheduled":

            raise ValueError(
                "Only scheduled appointments "
                "can change status."
            )

        if status == "Completed":

            scheduled_at = datetime.fromisoformat(
                row["appointment_date"]
                + "T"
                + row["appointment_time"]
            )

            if scheduled_at > datetime.now():

                raise ValueError(
                    "A future appointment cannot "
                    "be marked as completed."
                )

        connection.execute(
            """
            UPDATE appointments
            SET status = ?
            WHERE appointment_id = ?
            """,
            (
                status,
                appointment_id
            )
        )

        connection.commit()

        return True

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


# ==========================================
# CANCEL APPOINTMENT
# ==========================================

def cancel_appointment(appointment_id):

    return update_appointment_status(
        appointment_id,
        "Cancelled"
    )


# ==========================================
# COMPLETE APPOINTMENT
# ==========================================

def complete_appointment(appointment_id):

    return update_appointment_status(
        appointment_id,
        "Completed"
    )


# ==========================================
# GET PATIENT OPTIONS
# ==========================================

def get_patient_options():

    connection = get_connection()

    try:

        rows = connection.execute(
            """
            SELECT
                patient_id,
                full_name,
                phone

            FROM patients

            ORDER BY full_name
            """
        ).fetchall()

        return [
            dict(row)
            for row in rows
        ]

    finally:

        connection.close()


# ==========================================
# GET DOCTOR OPTIONS
# ==========================================

def get_doctor_options():

    connection = get_connection()

    try:

        rows = connection.execute(
            """
            SELECT
                doctor_id,
                full_name,
                specialization,
                consultation_fee

            FROM doctors

            WHERE status = 'Available'

            ORDER BY full_name
            """
        ).fetchall()

        return [
            dict(row)
            for row in rows
        ]

    finally:

        connection.close()