from datetime import date
import sqlite3

from database import get_connection


# ==========================================
# GET PATIENTS
# ==========================================

def get_medical_patients():

    connection = get_connection()

    try:

        return connection.execute("""

            SELECT
                patient_id,
                full_name,
                gender,
                blood_group,
                phone

            FROM patients

            ORDER BY full_name

        """).fetchall()

    finally:

        connection.close()


# ==========================================
# GET DOCTORS
# ==========================================

def get_medical_doctors():

    connection = get_connection()

    try:

        return connection.execute("""

            SELECT
                doctor_id,
                full_name,
                specialization,
                status

            FROM doctors

            ORDER BY full_name

        """).fetchall()

    finally:

        connection.close()


# ==========================================
# VALIDATE MEDICAL RECORD
# ==========================================

def validate_medical_record(
    patient_id,
    doctor_id,
    diagnosis,
    record_date
):

    try:

        if int(patient_id) <= 0:
            raise ValueError

    except (ValueError, TypeError):

        raise ValueError(
            "Select a valid patient."
        )

    try:

        if int(doctor_id) <= 0:
            raise ValueError

    except (ValueError, TypeError):

        raise ValueError(
            "Select a valid doctor."
        )

    diagnosis = str(diagnosis or "").strip()

    if not diagnosis:

        raise ValueError(
            "Diagnosis is required."
        )

    if not record_date:

        raise ValueError(
            "Record date is required."
        )

    try:

        parsed_date = date.fromisoformat(
            record_date
        )

    except (ValueError, TypeError):

        raise ValueError(
            "Enter a valid record date (YYYY-MM-DD)."
        )

    if parsed_date > date.today():

        raise ValueError(
            "Record date cannot be in the future."
        )

    return True


# ==========================================
# VALIDATE PATIENT AND DOCTOR REFERENCES
# ==========================================

def validate_references(
    connection,
    patient_id,
    doctor_id,
    record_date
):

    patient = connection.execute("""

        SELECT
            patient_id,
            date_of_birth

        FROM patients

        WHERE patient_id = ?

    """, (patient_id,)).fetchone()

    if not patient:

        raise ValueError(
            "Selected patient does not exist."
        )

    doctor = connection.execute("""

        SELECT doctor_id

        FROM doctors

        WHERE doctor_id = ?

    """, (doctor_id,)).fetchone()

    if not doctor:

        raise ValueError(
            "Selected doctor does not exist."
        )

    birth_date = date.fromisoformat(
        patient["date_of_birth"]
    )

    medical_date = date.fromisoformat(
        record_date
    )

    if medical_date < birth_date:

        raise ValueError(
            "Medical record date cannot be before patient date of birth."
        )


# ==========================================
# ADD MEDICAL RECORD
# ==========================================

def add_medical_record(
    patient_id,
    doctor_id,
    diagnosis,
    treatment="",
    prescription="",
    notes="",
    record_date=None
):

    if record_date is None:

        record_date = date.today().isoformat()

    try:

        validate_medical_record(
            patient_id,
            doctor_id,
            diagnosis,
            record_date
        )

    except ValueError as error:

        return False, str(error)

    connection = get_connection()

    try:

        connection.execute(
            "BEGIN IMMEDIATE"
        )

        validate_references(
            connection,
            patient_id,
            doctor_id,
            record_date
        )

        cursor = connection.execute("""

            INSERT INTO medical_records (

                patient_id,
                doctor_id,
                diagnosis,
                treatment,
                prescription,
                notes,
                record_date

            )

            VALUES (?, ?, ?, ?, ?, ?, ?)

        """, (

            patient_id,
            doctor_id,
            diagnosis.strip(),
            str(treatment or "").strip(),
            str(prescription or "").strip(),
            str(notes or "").strip(),
            date.fromisoformat(record_date).isoformat()

        ))

        record_id = cursor.lastrowid

        connection.commit()

        return True, f"MED-{record_id:04d}"

    except (ValueError, sqlite3.Error) as error:

        connection.rollback()

        return False, str(error)

    finally:

        connection.close()


# ==========================================
# GET ALL MEDICAL RECORDS
# ==========================================

def get_all_medical_records(
    search="",
    patient_id=None,
    doctor_id=None,
    date_filter=None
):

    connection = get_connection()

    try:

        query = """

            SELECT

                mr.record_id,
                mr.patient_id,
                mr.doctor_id,

                p.full_name AS patient_name,
                p.gender,
                p.blood_group,

                d.full_name AS doctor_name,
                d.specialization,

                mr.diagnosis,
                mr.treatment,
                mr.prescription,
                mr.notes,
                mr.record_date

            FROM medical_records mr

            JOIN patients p

                ON mr.patient_id = p.patient_id

            JOIN doctors d

                ON mr.doctor_id = d.doctor_id

            WHERE 1 = 1

        """

        parameters = []

        if search and search.strip():

            keyword = f"%{search.strip()}%"

            query += """

                AND (

                    p.full_name LIKE ?

                    OR d.full_name LIKE ?

                    OR mr.diagnosis LIKE ?

                    OR mr.treatment LIKE ?

                    OR mr.prescription LIKE ?

                    OR printf(
                        'MED-%04d',
                        mr.record_id
                    ) LIKE ?

                )

            """

            parameters.extend(
                [keyword] * 6
            )

        if patient_id is not None:

            query += """

                AND mr.patient_id = ?

            """

            parameters.append(patient_id)

        if doctor_id is not None:

            query += """

                AND mr.doctor_id = ?

            """

            parameters.append(doctor_id)

        if date_filter:

            query += """

                AND mr.record_date = ?

            """

            parameters.append(date_filter)

        query += """

            ORDER BY

                mr.record_date DESC,
                mr.record_id DESC

        """

        return connection.execute(

            query,
            parameters

        ).fetchall()

    finally:

        connection.close()


# ==========================================
# GET SINGLE MEDICAL RECORD
# ==========================================

def get_medical_record(record_id):

    connection = get_connection()

    try:

        return connection.execute("""

            SELECT

                mr.*,

                p.full_name AS patient_name,
                p.gender,
                p.blood_group,
                p.date_of_birth,
                p.phone,

                d.full_name AS doctor_name,
                d.specialization

            FROM medical_records mr

            JOIN patients p

                ON mr.patient_id = p.patient_id

            JOIN doctors d

                ON mr.doctor_id = d.doctor_id

            WHERE mr.record_id = ?

        """, (record_id,)).fetchone()

    finally:

        connection.close()


# ==========================================
# UPDATE MEDICAL RECORD
# ==========================================

def update_medical_record(
    record_id,
    patient_id,
    doctor_id,
    diagnosis,
    treatment="",
    prescription="",
    notes="",
    record_date=None
):

    try:

        validate_medical_record(
            patient_id,
            doctor_id,
            diagnosis,
            record_date
        )

    except ValueError as error:

        return False, str(error)

    connection = get_connection()

    try:

        connection.execute(
            "BEGIN IMMEDIATE"
        )

        existing_record = connection.execute("""

            SELECT record_id

            FROM medical_records

            WHERE record_id = ?

        """, (record_id,)).fetchone()

        if not existing_record:

            raise ValueError(
                "Medical record does not exist."
            )

        validate_references(
            connection,
            patient_id,
            doctor_id,
            record_date
        )

        connection.execute("""

            UPDATE medical_records

            SET

                patient_id = ?,
                doctor_id = ?,
                diagnosis = ?,
                treatment = ?,
                prescription = ?,
                notes = ?,
                record_date = ?

            WHERE record_id = ?

        """, (

            patient_id,
            doctor_id,
            diagnosis.strip(),
            str(treatment or "").strip(),
            str(prescription or "").strip(),
            str(notes or "").strip(),
            date.fromisoformat(record_date).isoformat(),
            record_id

        ))

        connection.commit()

        return True, "Medical record updated successfully."

    except (ValueError, sqlite3.Error) as error:

        connection.rollback()

        return False, str(error)

    finally:

        connection.close()


# ==========================================
# DELETE MEDICAL RECORD
# ==========================================

def delete_medical_record(record_id):

    connection = get_connection()

    try:

        connection.execute(
            "BEGIN IMMEDIATE"
        )

        cursor = connection.execute("""

            DELETE FROM medical_records

            WHERE record_id = ?

        """, (record_id,))

        if cursor.rowcount == 0:

            raise ValueError(
                "Medical record does not exist."
            )

        connection.commit()

        return True, "Medical record deleted successfully."

    except (ValueError, sqlite3.Error) as error:

        connection.rollback()

        return False, str(error)

    finally:

        connection.close()


# ==========================================
# GET PATIENT MEDICAL HISTORY
# ==========================================

def get_patient_medical_history(patient_id):

    if patient_id is None:

        return []

    return get_all_medical_records(

        patient_id=patient_id

    )


# ==========================================
# GET PATIENT HISTORY SUMMARY
# ==========================================

def get_patient_history_summary(patient_id):

    connection = get_connection()

    try:

        result = connection.execute("""

            SELECT

                COUNT(*) AS total_records,

                COUNT(
                    DISTINCT doctor_id
                ) AS doctors_consulted,

                MIN(record_date) AS first_visit,

                MAX(record_date) AS latest_visit

            FROM medical_records

            WHERE patient_id = ?

        """, (patient_id,)).fetchone()

        return dict(result)

    finally:

        connection.close()


# ==========================================
# MEDICAL RECORD STATISTICS
# ==========================================

def get_medical_record_statistics():

    connection = get_connection()

    try:

        result = connection.execute("""

            SELECT

                COUNT(*) AS total_records,

                COUNT(
                    DISTINCT patient_id
                ) AS patients_treated,

                COUNT(

                    CASE

                        WHEN record_date = ?

                        THEN 1

                    END

                ) AS todays_records,

                COUNT(
                    DISTINCT doctor_id
                ) AS doctors_involved

            FROM medical_records

        """, (

            date.today().isoformat(),

        )).fetchone()

        return dict(result)

    finally:

        connection.close()