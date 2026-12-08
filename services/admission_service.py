import sqlite3
import math

from datetime import date
from database import get_connection


# ==========================================
# BED VALIDATION
# ==========================================

def validate_bed(data):

    bed_number = str(
        data.get("bed_number") or ""
    ).strip().upper()

    ward_name = str(
        data.get("ward_name") or ""
    ).strip()

    bed_type = str(
        data.get("bed_type") or ""
    ).strip()

    if not bed_number:
        raise ValueError("Bed number is required.")

    if not ward_name:
        raise ValueError("Select a ward.")

    if bed_type not in [
        "General",
        "Private",
        "ICU",
        "Emergency"
    ]:
        raise ValueError("Select a valid bed type.")

    try:

        daily_charge = float(
            data.get("daily_charge")
        )

    except (ValueError, TypeError, OverflowError):

        raise ValueError(
            "Enter a valid daily bed charge."
        )

    if not math.isfinite(daily_charge):

        raise ValueError(
            "Daily charge must be a finite number."
        )

    if daily_charge < 0:

        raise ValueError(
            "Daily charge cannot be negative."
        )

    return {
        "bed_number": bed_number,
        "ward_name": ward_name,
        "bed_type": bed_type,
        "daily_charge": round(daily_charge, 2)
    }


# ==========================================
# ADD HOSPITAL BED
# ==========================================

def add_bed(data):

    data = validate_bed(data)

    connection = get_connection()

    try:

        cursor = connection.execute(
            """
            INSERT INTO beds (
                bed_number,
                ward_name,
                bed_type,
                daily_charge,
                status
            )
            VALUES (?, ?, ?, ?, 'Available')
            """,
            (
                data["bed_number"],
                data["ward_name"],
                data["bed_type"],
                data["daily_charge"]
            )
        )

        connection.commit()

        return cursor.lastrowid

    except sqlite3.IntegrityError as error:

        connection.rollback()

        raise ValueError(
            "Bed number already exists or is invalid."
        ) from error

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


# ==========================================
# GET ALL BEDS
# ==========================================

def get_all_beds(
    search="",
    status="All",
    bed_type="All"
):

    connection = get_connection()

    try:

        query = """
            SELECT *
            FROM beds
            WHERE 1 = 1
        """

        parameters = []

        if search.strip():

            keyword = f"%{search.strip()}%"

            query += """
                AND (
                    bed_number LIKE ?
                    OR ward_name LIKE ?
                    OR bed_type LIKE ?
                )
            """

            parameters.extend(
                [keyword, keyword, keyword]
            )

        if status != "All":

            query += " AND status = ?"
            parameters.append(status)

        if bed_type != "All":

            query += " AND bed_type = ?"
            parameters.append(bed_type)

        query += " ORDER BY bed_number"

        rows = connection.execute(
            query,
            parameters
        ).fetchall()

        return [dict(row) for row in rows]

    finally:

        connection.close()


# ==========================================
# GET AVAILABLE BEDS
# ==========================================

def get_available_beds():

    return get_all_beds(status="Available")


# ==========================================
# GET SINGLE BED
# ==========================================

def get_bed(bed_id):

    connection = get_connection()

    try:

        row = connection.execute(
            """
            SELECT *
            FROM beds
            WHERE bed_id = ?
            """,
            (bed_id,)
        ).fetchone()

        return dict(row) if row else None

    finally:

        connection.close()


# ==========================================
# UPDATE BED DETAILS
# ==========================================

def update_bed(bed_id, data):

    data = validate_bed(data)

    connection = get_connection()

    try:

        connection.execute("BEGIN IMMEDIATE")

        bed = connection.execute(
            """
            SELECT *
            FROM beds
            WHERE bed_id = ?
            """,
            (bed_id,)
        ).fetchone()

        if bed is None:

            raise ValueError("Bed not found.")

        if bed["status"] == "Occupied":

            raise ValueError(
                "Occupied bed details cannot be changed."
            )

        connection.execute(
            """
            UPDATE beds
            SET
                bed_number = ?,
                ward_name = ?,
                bed_type = ?,
                daily_charge = ?
            WHERE bed_id = ?
            """,
            (
                data["bed_number"],
                data["ward_name"],
                data["bed_type"],
                data["daily_charge"],
                bed_id
            )
        )

        connection.commit()

        return True

    except sqlite3.IntegrityError as error:

        connection.rollback()

        raise ValueError(
            "Bed number already exists."
        ) from error

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


# ==========================================
# UPDATE BED STATUS
# ==========================================

def update_bed_status(bed_id, status):

    if status not in [
        "Available",
        "Maintenance"
    ]:

        raise ValueError(
            "Invalid manual bed status."
        )

    connection = get_connection()

    try:

        connection.execute("BEGIN IMMEDIATE")

        bed = connection.execute(
            """
            SELECT *
            FROM beds
            WHERE bed_id = ?
            """,
            (bed_id,)
        ).fetchone()

        if bed is None:

            raise ValueError("Bed not found.")

        active_admission = connection.execute(
            """
            SELECT admission_id
            FROM admissions
            WHERE bed_id = ?
            AND status = 'Admitted'
            """,
            (bed_id,)
        ).fetchone()

        if (
            bed["status"] == "Occupied"
            or active_admission is not None
        ):

            raise ValueError(
                "Occupied beds cannot be manually changed. "
                "Discharge the patient first."
            )

        connection.execute(
            """
            UPDATE beds
            SET status = ?
            WHERE bed_id = ?
            """,
            (status, bed_id)
        )

        connection.commit()

        return True

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


# ==========================================
# DELETE BED
# ==========================================

def delete_bed(bed_id):

    connection = get_connection()

    try:

        connection.execute("BEGIN IMMEDIATE")

        bed = connection.execute(
            """
            SELECT status
            FROM beds
            WHERE bed_id = ?
            """,
            (bed_id,)
        ).fetchone()

        if bed is None:

            raise ValueError("Bed not found.")

        if bed["status"] == "Occupied":

            raise ValueError(
                "Occupied bed cannot be deleted."
            )

        connection.execute(
            """
            DELETE FROM beds
            WHERE bed_id = ?
            """,
            (bed_id,)
        )

        connection.commit()

        return True

    except sqlite3.IntegrityError as error:

        connection.rollback()

        raise ValueError(
            "Cannot delete a bed with admission history."
        ) from error

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


# ==========================================
# ADMISSION VALIDATION
# ==========================================

def validate_admission(data):

    try:

        patient_id = int(data.get("patient_id"))
        doctor_id = int(data.get("doctor_id"))
        bed_id = int(data.get("bed_id"))

        if min(patient_id, doctor_id, bed_id) <= 0:
            raise ValueError

    except (ValueError, TypeError):

        raise ValueError(
            "Select a valid patient, doctor and bed."
        )

    admission_date = str(
        data.get("admission_date") or ""
    ).strip()

    reason = str(
        data.get("admission_reason") or ""
    ).strip()

    try:

        parsed_date = date.fromisoformat(
            admission_date
        )

        if parsed_date.isoformat() != admission_date:
            raise ValueError

    except ValueError:

        raise ValueError(
            "Admission date must be in YYYY-MM-DD format."
        )

    if parsed_date > date.today():

        raise ValueError(
            "Admission date cannot be in the future."
        )

    if not reason:

        raise ValueError(
            "Enter the admission reason."
        )

    return {
        "patient_id": patient_id,
        "doctor_id": doctor_id,
        "bed_id": bed_id,
        "admission_date": admission_date,
        "admission_reason": reason
    }


# ==========================================
# ADMIT PATIENT
# ==========================================

def admit_patient(data):

    data = validate_admission(data)

    connection = get_connection()

    try:

        connection.execute("BEGIN IMMEDIATE")

        patient = connection.execute(
            """
            SELECT patient_id
            FROM patients
            WHERE patient_id = ?
            """,
            (data["patient_id"],)
        ).fetchone()

        if patient is None:

            raise ValueError("Patient not found.")

        doctor = connection.execute(
            """
            SELECT doctor_id, status
            FROM doctors
            WHERE doctor_id = ?
            """,
            (data["doctor_id"],)
        ).fetchone()

        if doctor is None:

            raise ValueError("Doctor not found.")

        if doctor["status"] != "Available":

            raise ValueError(
                "Selected doctor is unavailable."
            )

        bed = connection.execute(
            """
            SELECT *
            FROM beds
            WHERE bed_id = ?
            """,
            (data["bed_id"],)
        ).fetchone()

        if bed is None:

            raise ValueError("Bed not found.")

        if bed["status"] != "Available":

            raise ValueError(
                "Selected bed is not available."
            )

        existing = connection.execute(
            """
            SELECT admission_id
            FROM admissions
            WHERE patient_id = ?
            AND status = 'Admitted'
            """,
            (data["patient_id"],)
        ).fetchone()

        if existing is not None:

            raise ValueError(
                "Patient is already admitted."
            )

        cursor = connection.execute(
            """
            INSERT INTO admissions (
                patient_id,
                doctor_id,
                bed_id,
                admission_date,
                admission_reason,
                status
            )
            VALUES (?, ?, ?, ?, ?, 'Admitted')
            """,
            (
                data["patient_id"],
                data["doctor_id"],
                data["bed_id"],
                data["admission_date"],
                data["admission_reason"]
            )
        )

        bed_update = connection.execute(
            """
            UPDATE beds
            SET status = 'Occupied'
            WHERE bed_id = ?
            AND status = 'Available'
            """,
            (data["bed_id"],)
        )

        if bed_update.rowcount != 1:

            raise ValueError(
                "Bed allocation failed."
            )

        connection.commit()

        return cursor.lastrowid

    except sqlite3.IntegrityError as error:

        connection.rollback()

        raise ValueError(
            "Patient or bed already has an active admission."
        ) from error

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


# ==========================================
# GET ADMISSION RECORDS
# ==========================================

def get_all_admissions(
    search="",
    status="All"
):

    connection = get_connection()

    try:

        query = """
            SELECT
                a.*,
                p.full_name AS patient_name,
                d.full_name AS doctor_name,
                b.bed_number,
                b.ward_name,
                b.bed_type,
                b.daily_charge

            FROM admissions a

            INNER JOIN patients p
                ON a.patient_id = p.patient_id

            INNER JOIN doctors d
                ON a.doctor_id = d.doctor_id

            INNER JOIN beds b
                ON a.bed_id = b.bed_id

            WHERE 1 = 1
        """

        parameters = []

        if search.strip():

            keyword = f"%{search.strip()}%"

            query += """
                AND (
                    p.full_name LIKE ?
                    OR d.full_name LIKE ?
                    OR b.bed_number LIKE ?
                    OR b.ward_name LIKE ?
                    OR printf(
                        'ADM-%04d',
                        a.admission_id
                    ) LIKE ?
                )
            """

            parameters.extend(
                [keyword] * 5
            )

        if status != "All":

            query += " AND a.status = ?"

            parameters.append(status)

        query += """
            ORDER BY a.admission_id DESC
        """

        rows = connection.execute(
            query,
            parameters
        ).fetchall()

        return [dict(row) for row in rows]

    finally:

        connection.close()


# ==========================================
# GET SINGLE ADMISSION
# ==========================================

def get_admission(admission_id):

    connection = get_connection()

    try:

        row = connection.execute(
            """
            SELECT *
            FROM admissions
            WHERE admission_id = ?
            """,
            (admission_id,)
        ).fetchone()

        return dict(row) if row else None

    finally:

        connection.close()


# ==========================================
# DISCHARGE PATIENT
# ==========================================

def discharge_patient(
    admission_id,
    discharge_date=None
):

    discharge_date = (
        discharge_date or date.today().isoformat()
    )

    try:

        parsed_discharge = date.fromisoformat(
            discharge_date
        )

        if parsed_discharge.isoformat() != discharge_date:
            raise ValueError

    except ValueError:

        raise ValueError(
            "Invalid discharge date."
        )

    if parsed_discharge > date.today():

        raise ValueError(
            "Discharge date cannot be in the future."
        )

    connection = get_connection()

    try:

        connection.execute("BEGIN IMMEDIATE")

        admission = connection.execute(
            """
            SELECT *
            FROM admissions
            WHERE admission_id = ?
            """,
            (admission_id,)
        ).fetchone()

        if admission is None:

            raise ValueError(
                "Admission record not found."
            )

        if admission["status"] != "Admitted":

            raise ValueError(
                "Patient is already discharged."
            )

        admitted_on = date.fromisoformat(
            admission["admission_date"]
        )

        if parsed_discharge < admitted_on:

            raise ValueError(
                "Discharge date cannot be before admission."
            )

        connection.execute(
            """
            UPDATE admissions
            SET
                discharge_date = ?,
                status = 'Discharged'
            WHERE admission_id = ?
            """,
            (
                discharge_date,
                admission_id
            )
        )

        bed_update = connection.execute(
            """
            UPDATE beds
            SET status = 'Available'
            WHERE bed_id = ?
            AND status = 'Occupied'
            """,
            (admission["bed_id"],)
        )

        if bed_update.rowcount != 1:

            raise ValueError(
                "Bed release failed. Check bed status."
            )

        connection.commit()

        return True

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


# ==========================================
# BED STATISTICS
# ==========================================

def get_bed_statistics():

    connection = get_connection()

    try:

        result = connection.execute(
            """
            SELECT
                COUNT(*) AS total,

                COALESCE(SUM(
                    CASE WHEN status = 'Available'
                    THEN 1 ELSE 0 END
                ), 0) AS available,

                COALESCE(SUM(
                    CASE WHEN status = 'Occupied'
                    THEN 1 ELSE 0 END
                ), 0) AS occupied,

                COALESCE(SUM(
                    CASE WHEN status = 'Maintenance'
                    THEN 1 ELSE 0 END
                ), 0) AS maintenance

            FROM beds
            """
        ).fetchone()

        return dict(result)

    finally:

        connection.close()