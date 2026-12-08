import sqlite3
import re
import math

from database import get_connection


# ==========================================
# DOCTOR VALIDATION
# ==========================================

def validate_doctor(data):

    full_name = str(
        data.get("full_name") or ""
    ).strip()

    specialization = str(
        data.get("specialization") or ""
    ).strip()

    qualification = str(
        data.get("qualification") or ""
    ).strip()

    phone = str(
        data.get("phone") or ""
    ).strip()

    email = str(
        data.get("email") or ""
    ).strip()

    status = str(
        data.get("status") or "Available"
    ).strip()

    # NAME VALIDATION

    if len(full_name) < 2:

        raise ValueError(
            "Enter a valid doctor name."
        )

    # SPECIALIZATION VALIDATION

    if not specialization or specialization == "Select Specialization":

        raise ValueError(
            "Select a valid specialization."
        )

    # QUALIFICATION VALIDATION

    if not qualification:

        raise ValueError(
            "Doctor qualification is required."
        )

    # PHONE VALIDATION

    if not re.fullmatch(r"[0-9]{10}", phone):

        raise ValueError(
            "Phone number must contain 10 digits."
        )

    # EMAIL VALIDATION

    if email and not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+",
        email
    ):

        raise ValueError(
            "Enter a valid email address."
        )

    # CONSULTATION FEE VALIDATION

    try:

        consultation_fee = float(
            data.get("consultation_fee", 0)
        )

    except (ValueError, TypeError, OverflowError):

        raise ValueError(
            "Enter a valid consultation fee."
        )

    if not math.isfinite(consultation_fee):

        raise ValueError(
            "Consultation fee must be a finite number."
        )

    if consultation_fee < 0:

        raise ValueError(
            "Consultation fee cannot be negative."
        )

    # STATUS VALIDATION

    if status not in ["Available", "Unavailable"]:

        raise ValueError(
            "Select a valid availability status."
        )

    return {
        "full_name": full_name,
        "specialization": specialization,
        "qualification": qualification,
        "phone": phone,
        "email": email,
        "consultation_fee": round(consultation_fee, 2),
        "status": status
    }


# ==========================================
# REGISTER DOCTOR
# ==========================================

def add_doctor(data):

    data = validate_doctor(data)

    connection = get_connection()

    try:

        cursor = connection.execute(
            """
            INSERT INTO doctors (
                full_name,
                specialization,
                qualification,
                phone,
                email,
                consultation_fee,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data["full_name"],
                data["specialization"],
                data["qualification"],
                data["phone"],
                data["email"],
                data["consultation_fee"],
                data["status"]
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
# GET ALL DOCTORS
# ==========================================

def get_all_doctors(
    search="",
    specialization="All",
    status="All"
):

    connection = get_connection()

    try:

        query = """
            SELECT *
            FROM doctors
            WHERE 1 = 1
        """

        parameters = []

        search = search.strip()

        if search:

            keyword = f"%{search}%"

            query += """
                AND (
                    full_name LIKE ?
                    OR specialization LIKE ?
                    OR phone LIKE ?
                    OR email LIKE ?
                    OR qualification LIKE ?
                    OR CAST(doctor_id AS TEXT) LIKE ?
                    OR printf('DOC-%04d', doctor_id) LIKE ?
                )
            """

            parameters.extend(
                [keyword] * 7
            )

        if specialization != "All":

            query += """
                AND specialization = ?
            """

            parameters.append(
                specialization
            )

        if status != "All":

            query += """
                AND status = ?
            """

            parameters.append(status)

        query += """
            ORDER BY doctor_id DESC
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
# GET SINGLE DOCTOR
# ==========================================

def get_doctor(doctor_id):

    connection = get_connection()

    try:

        row = connection.execute(
            """
            SELECT *
            FROM doctors
            WHERE doctor_id = ?
            """,
            (doctor_id,)
        ).fetchone()

        return dict(row) if row else None

    finally:

        connection.close()


# ==========================================
# UPDATE DOCTOR
# ==========================================

def update_doctor(doctor_id, data):

    data = validate_doctor(data)

    connection = get_connection()

    try:

        cursor = connection.execute(
            """
            UPDATE doctors
            SET
                full_name = ?,
                specialization = ?,
                qualification = ?,
                phone = ?,
                email = ?,
                consultation_fee = ?,
                status = ?
            WHERE doctor_id = ?
            """,
            (
                data["full_name"],
                data["specialization"],
                data["qualification"],
                data["phone"],
                data["email"],
                data["consultation_fee"],
                data["status"],
                doctor_id
            )
        )

        if cursor.rowcount == 0:

            raise ValueError(
                "Doctor not found."
            )

        connection.commit()

        return True

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


# ==========================================
# DELETE DOCTOR
# ==========================================

def delete_doctor(doctor_id):

    connection = get_connection()

    try:

        cursor = connection.execute(
            """
            DELETE FROM doctors
            WHERE doctor_id = ?
            """,
            (doctor_id,)
        )

        if cursor.rowcount == 0:

            raise ValueError(
                "Doctor not found."
            )

        connection.commit()

        return True

    except sqlite3.IntegrityError:

        connection.rollback()

        raise ValueError(
            "Cannot delete doctor because related "
            "appointments, admissions or medical "
            "records exist."
        )

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


# ==========================================
# CHECK DUPLICATE DOCTOR
# ==========================================

def check_duplicate_doctor(
    full_name,
    phone,
    exclude_id=None
):

    connection = get_connection()

    try:

        query = """
            SELECT doctor_id
            FROM doctors
            WHERE LOWER(full_name) = LOWER(?)
            AND phone = ?
        """

        parameters = [
            full_name.strip(),
            phone.strip()
        ]

        if exclude_id is not None:

            query += """
                AND doctor_id != ?
            """

            parameters.append(
                exclude_id
            )

        row = connection.execute(
            query,
            parameters
        ).fetchone()

        return row is not None

    finally:

        connection.close()


# ==========================================
# GET AVAILABLE DOCTORS
# ==========================================

def get_available_doctors():

    connection = get_connection()

    try:

        rows = connection.execute(
            """
            SELECT *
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


# ==========================================
# GET SPECIALIZATIONS
# ==========================================

def get_specializations():

    connection = get_connection()

    try:

        rows = connection.execute(
            """
            SELECT DISTINCT specialization
            FROM doctors
            ORDER BY specialization
            """
        ).fetchall()

        return [
            row["specialization"]
            for row in rows
        ]

    finally:

        connection.close()