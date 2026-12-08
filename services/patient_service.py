import sqlite3
import re

from datetime import date
from database import get_connection


# ==========================================
# PATIENT VALIDATION
# ==========================================

def validate_patient(data):

    full_name = str(data.get("full_name") or "").strip()
    dob = str(data.get("date_of_birth") or "").strip()
    gender = str(data.get("gender") or "").strip()
    phone = str(data.get("phone") or "").strip()
    email = str(data.get("email") or "").strip()
    blood_group = str(data.get("blood_group") or "").strip()
    emergency_contact = str(
        data.get("emergency_contact") or ""
    ).strip()

    if len(full_name) < 2:
        raise ValueError("Enter a valid patient name.")

    if not dob:
        raise ValueError("Date of birth is required.")

    try:
        parsed_date = date.fromisoformat(dob)

        if parsed_date.isoformat() != dob:
            raise ValueError

    except ValueError:
        raise ValueError(
            "Date of birth must be in YYYY-MM-DD format."
        )

    if parsed_date > date.today():
        raise ValueError(
            "Date of birth cannot be in the future."
        )

    if gender not in ["Male", "Female", "Other"]:
        raise ValueError("Select a valid gender.")

    if not re.fullmatch(r"[0-9]{10}", phone):
        raise ValueError(
            "Phone number must contain 10 digits."
        )

    if email and not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+",
        email
    ):
        raise ValueError("Enter a valid email address.")

    valid_blood_groups = [
        "A+", "A-",
        "B+", "B-",
        "AB+", "AB-",
        "O+", "O-",
        "Unknown",
        ""
    ]

    if blood_group not in valid_blood_groups:
        raise ValueError("Select a valid blood group.")

    if emergency_contact and not re.fullmatch(
        r"[0-9]{10}",
        emergency_contact
    ):
        raise ValueError(
            "Emergency contact must contain 10 digits."
        )

    return {
        "full_name": full_name,
        "date_of_birth": dob,
        "gender": gender,
        "blood_group": blood_group,
        "phone": phone,
        "email": email,
        "address": str(data.get("address") or "").strip(),
        "emergency_contact": emergency_contact
    }


# ==========================================
# ADD PATIENT
# ==========================================

def add_patient(data):

    data = validate_patient(data)

    connection = get_connection()

    try:

        cursor = connection.execute(
            """
            INSERT INTO patients (
                full_name,
                date_of_birth,
                gender,
                blood_group,
                phone,
                email,
                address,
                emergency_contact
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data["full_name"],
                data["date_of_birth"],
                data["gender"],
                data["blood_group"],
                data["phone"],
                data["email"],
                data["address"],
                data["emergency_contact"]
            )
        )

        connection.commit()

        return cursor.lastrowid

    except sqlite3.Error:

        connection.rollback()
        raise

    finally:

        connection.close()


# ==========================================
# GET ALL PATIENTS
# ==========================================

def get_all_patients(
    search="",
    gender="All",
    blood_group="All"
):

    connection = get_connection()

    try:

        query = """
            SELECT *
            FROM patients
            WHERE 1 = 1
        """

        parameters = []

        search = search.strip()

        if search:

            query += """
                AND (
                    full_name LIKE ?
                    OR phone LIKE ?
                    OR email LIKE ?
                    OR CAST(patient_id AS TEXT) LIKE ?
                )
            """

            keyword = f"%{search}%"

            parameters.extend(
                [keyword, keyword, keyword, keyword]
            )

        if gender != "All":

            query += " AND gender = ?"
            parameters.append(gender)

        if blood_group != "All":

            query += " AND blood_group = ?"
            parameters.append(blood_group)

        query += " ORDER BY patient_id DESC"

        rows = connection.execute(
            query,
            parameters
        ).fetchall()

        return [dict(row) for row in rows]

    finally:

        connection.close()


# ==========================================
# GET SINGLE PATIENT
# ==========================================

def get_patient(patient_id):

    connection = get_connection()

    try:

        row = connection.execute(
            """
            SELECT *
            FROM patients
            WHERE patient_id = ?
            """,
            (patient_id,)
        ).fetchone()

        return dict(row) if row else None

    finally:

        connection.close()


# ==========================================
# UPDATE PATIENT
# ==========================================

def update_patient(patient_id, data):

    data = validate_patient(data)

    connection = get_connection()

    try:

        cursor = connection.execute(
            """
            UPDATE patients
            SET
                full_name = ?,
                date_of_birth = ?,
                gender = ?,
                blood_group = ?,
                phone = ?,
                email = ?,
                address = ?,
                emergency_contact = ?
            WHERE patient_id = ?
            """,
            (
                data["full_name"],
                data["date_of_birth"],
                data["gender"],
                data["blood_group"],
                data["phone"],
                data["email"],
                data["address"],
                data["emergency_contact"],
                patient_id
            )
        )

        if cursor.rowcount == 0:
            raise ValueError("Patient not found.")

        connection.commit()

        return True

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


# ==========================================
# DELETE PATIENT
# ==========================================

def delete_patient(patient_id):

    connection = get_connection()

    try:

        cursor = connection.execute(
            """
            DELETE FROM patients
            WHERE patient_id = ?
            """,
            (patient_id,)
        )

        if cursor.rowcount == 0:
            raise ValueError("Patient not found.")

        connection.commit()

        return True

    except sqlite3.IntegrityError:

        connection.rollback()

        raise ValueError(
            "Cannot delete patient because related "
            "hospital records exist."
        )

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


# ==========================================
# CHECK POSSIBLE DUPLICATE PATIENT
# ==========================================

def check_duplicate_patient(
    full_name,
    phone,
    exclude_id=None
):

    connection = get_connection()

    try:

        query = """
            SELECT patient_id
            FROM patients
            WHERE LOWER(full_name) = LOWER(?)
            AND phone = ?
        """

        parameters = [
            full_name.strip(),
            phone.strip()
        ]

        if exclude_id is not None:

            query += " AND patient_id != ?"
            parameters.append(exclude_id)

        row = connection.execute(
            query,
            parameters
        ).fetchone()

        return row is not None

    finally:

        connection.close()