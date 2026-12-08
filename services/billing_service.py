from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from database import get_connection


# ==========================================
# PAYMENT METHODS
# ==========================================

VALID_PAYMENT_METHODS = (
    "Cash",
    "UPI",
    "Card",
    "Bank Transfer"
)


# ==========================================
# MONEY VALIDATION
# ==========================================

def money(value):

    try:

        if value is None or str(value).strip() == "":
            value = 0

        amount = Decimal(str(value))

        if not amount.is_finite():
            raise ValueError("Invalid amount.")

        if amount < 0:
            raise ValueError("Amount cannot be negative.")

        return amount.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )

    except (InvalidOperation, TypeError):

        raise ValueError("Enter a valid amount.")


# ==========================================
# GET PATIENTS FOR BILLING
# ==========================================

def get_billing_patients():

    connection = get_connection()

    try:

        return connection.execute("""

            SELECT
                patient_id,
                full_name,
                phone

            FROM patients

            ORDER BY full_name

        """).fetchall()

    finally:

        connection.close()


# ==========================================
# GET DOCTORS FOR BILLING
# ==========================================

def get_billing_doctors():

    connection = get_connection()

    try:

        return connection.execute("""

            SELECT
                doctor_id,
                full_name,
                specialization,
                consultation_fee

            FROM doctors

            ORDER BY full_name

        """).fetchall()

    finally:

        connection.close()


# ==========================================
# GET PATIENT ADMISSIONS
# ==========================================

def get_patient_admissions(patient_id):

    connection = get_connection()

    try:

        return connection.execute("""

            SELECT
                a.admission_id,
                a.patient_id,
                a.doctor_id,
                a.admission_date,
                a.discharge_date,
                a.status,

                b.bed_number,
                b.ward_name,
                b.bed_type,
                b.daily_charge,

                d.full_name AS doctor_name,
                d.consultation_fee

            FROM admissions a

            JOIN beds b
                ON a.bed_id = b.bed_id

            JOIN doctors d
                ON a.doctor_id = d.doctor_id

            WHERE a.patient_id = ?

            ORDER BY a.admission_id DESC

        """, (patient_id,)).fetchall()

    finally:

        connection.close()


# ==========================================
# CALCULATE BED DAYS
# ==========================================

def calculate_bed_days(
    admission_date,
    discharge_date=None
):

    start_date = date.fromisoformat(
        admission_date
    )

    end_date = (
        date.fromisoformat(discharge_date)
        if discharge_date
        else date.today()
    )

    if end_date < start_date:

        raise ValueError(
            "Discharge date cannot be before admission date."
        )

    return max(
        1,
        (end_date - start_date).days
    )


# ==========================================
# CALCULATE BILL
# ==========================================

def calculate_bill(
    consultation_charge=0,
    bed_days=0,
    bed_daily_charge=0,
    medicine_charge=0,
    treatment_charge=0,
    other_charge=0,
    discount_amount=0,
    paid_amount=0
):

    consultation = money(consultation_charge)

    daily_charge = money(bed_daily_charge)

    medicine = money(medicine_charge)

    treatment = money(treatment_charge)

    other = money(other_charge)

    discount = money(discount_amount)

    paid = money(paid_amount)

    try:

        days = int(str(bed_days))

    except (ValueError, TypeError):

        raise ValueError(
            "Enter valid bed days."
        )

    if days < 0:

        raise ValueError(
            "Bed days cannot be negative."
        )

    bed_charge = daily_charge * days

    subtotal = (
        consultation
        + bed_charge
        + medicine
        + treatment
        + other
    )

    if discount > subtotal:

        raise ValueError(
            "Discount cannot exceed subtotal."
        )

    total = subtotal - discount

    if paid > total:

        raise ValueError(
            "Paid amount cannot exceed total bill."
        )

    balance = total - paid

    if balance == 0:

        payment_status = "Paid"

    elif paid == 0:

        payment_status = "Pending"

    else:

        payment_status = "Partial"

    return {

        "consultation_charge": float(consultation),

        "bed_days": days,

        "bed_daily_charge": float(daily_charge),

        "bed_charge": float(bed_charge),

        "medicine_charge": float(medicine),

        "treatment_charge": float(treatment),

        "other_charge": float(other),

        "subtotal": float(subtotal),

        "discount_amount": float(discount),

        "total_amount": float(total),

        "paid_amount": float(paid),

        "balance_amount": float(balance),

        "payment_status": payment_status

    }


# ==========================================
# INSERT PAYMENT TRANSACTION
# ==========================================

def insert_payment_transaction(
    connection,
    bill_id,
    amount,
    payment_method,
    transaction_type,
    notes=""
):

    payment_amount = money(amount)

    if payment_amount <= 0:

        raise ValueError(
            "Transaction amount must be greater than zero."
        )

    if payment_method not in VALID_PAYMENT_METHODS:

        raise ValueError(
            "Select a valid payment method."
        )

    if transaction_type not in (
        "Initial Payment",
        "Additional Payment"
    ):

        raise ValueError(
            "Invalid transaction type."
        )

    cursor = connection.execute("""

        INSERT INTO payment_transactions (

            bill_id,
            amount,
            payment_method,
            transaction_type,
            notes

        )

        VALUES (?, ?, ?, ?, ?)

    """, (

        bill_id,

        float(payment_amount),

        payment_method,

        transaction_type,

        str(notes or "").strip()

    ))

    return cursor.lastrowid


# ==========================================
# GENERATE BILL
# ==========================================

def create_bill(
    patient_id,
    description,
    billing_type="OPD",
    doctor_id=None,
    admission_id=None,
    consultation_charge=0,
    bed_days=0,
    bed_daily_charge=0,
    medicine_charge=0,
    treatment_charge=0,
    other_charge=0,
    discount_amount=0,
    paid_amount=0,
    payment_method=None,
    notes="",
    bill_date=None
):

    if not patient_id:

        return False, "Select a valid patient."

    description = str(
        description or ""
    ).strip()

    if not description:

        return False, "Bill description is required."

    if billing_type not in ("OPD", "IPD"):

        return False, "Invalid billing type."

    bill_date = (
        bill_date
        or date.today().isoformat()
    )

    try:

        parsed_date = date.fromisoformat(
            bill_date
        )

        if parsed_date > date.today():

            return False, "Bill date cannot be in the future."

    except (ValueError, TypeError):

        return False, "Enter a valid bill date."

    connection = get_connection()

    try:

        connection.execute(
            "BEGIN IMMEDIATE"
        )

        # ==================================
        # VERIFY PATIENT
        # ==================================

        patient = connection.execute("""

            SELECT patient_id

            FROM patients

            WHERE patient_id = ?

        """, (patient_id,)).fetchone()

        if not patient:

            raise ValueError(
                "Patient does not exist."
            )

        # ==================================
        # VERIFY DOCTOR
        # ==================================

        if doctor_id:

            doctor = connection.execute("""

                SELECT doctor_id

                FROM doctors

                WHERE doctor_id = ?

            """, (doctor_id,)).fetchone()

            if not doctor:

                raise ValueError(
                    "Doctor does not exist."
                )

        # ==================================
        # IPD BILLING VALIDATION
        # ==================================

        if billing_type == "IPD":

            if not admission_id:

                raise ValueError(
                    "Select an admission record."
                )

            admission = connection.execute("""

                SELECT

                    a.patient_id,

                    a.doctor_id,

                    a.admission_date,

                    a.discharge_date,

                    a.status,

                    b.daily_charge

                FROM admissions a

                JOIN beds b
                    ON a.bed_id = b.bed_id

                WHERE a.admission_id = ?

            """, (admission_id,)).fetchone()

            if not admission:

                raise ValueError(
                    "Admission record does not exist."
                )

            if admission["patient_id"] != int(patient_id):

                raise ValueError(
                    "Admission does not belong to selected patient."
                )

            if admission["status"] != "Discharged":

                raise ValueError(
                    "Discharge the patient before generating the final IPD bill."
                )

            if not admission["discharge_date"]:

                raise ValueError(
                    "Discharge date is missing."
                )

            # ==============================
            # PREVENT DUPLICATE IPD BILL
            # ==============================

            existing_bill = connection.execute("""

                SELECT bill_id

                FROM bill_details

                WHERE admission_id = ?

            """, (admission_id,)).fetchone()

            if existing_bill:

                raise ValueError(
                    "A bill already exists for this admission."
                )

            doctor_id = admission["doctor_id"]

            bed_days = calculate_bed_days(

                admission["admission_date"],

                admission["discharge_date"]

            )

            bed_daily_charge = admission[
                "daily_charge"
            ]

            if parsed_date < date.fromisoformat(
                admission["discharge_date"]
            ):

                raise ValueError(
                    "Bill date cannot be before discharge date."
                )

        # ==================================
        # OPD BILLING
        # ==================================

        else:

            admission_id = None

            bed_days = 0

            bed_daily_charge = 0

        # ==================================
        # CALCULATE BILL AMOUNT
        # ==================================

        calculation = calculate_bill(

            consultation_charge,

            bed_days,

            bed_daily_charge,

            medicine_charge,

            treatment_charge,

            other_charge,

            discount_amount,

            paid_amount

        )

        # ==================================
        # PAYMENT METHOD VALIDATION
        # ==================================

        if calculation["paid_amount"] > 0:

            if payment_method not in VALID_PAYMENT_METHODS:

                raise ValueError(
                    "Select a valid payment method."
                )

        else:

            payment_method = None

        # ==================================
        # LEGACY BILL STATUS
        # ==================================

        legacy_status = (

            "Paid"

            if calculation["payment_status"] == "Paid"

            else "Pending"

        )

        # ==================================
        # CREATE MAIN BILL
        # ==================================

        cursor = connection.execute("""

            INSERT INTO bills (

                patient_id,

                description,

                amount,

                bill_date,

                payment_status,

                payment_method

            )

            VALUES (?, ?, ?, ?, ?, ?)

        """, (

            patient_id,

            description,

            calculation["total_amount"],

            bill_date,

            legacy_status,

            payment_method

        ))

        bill_id = cursor.lastrowid

        # ==================================
        # CREATE DETAILED BILL
        # ==================================

        connection.execute("""

            INSERT INTO bill_details (

                bill_id,

                doctor_id,

                admission_id,

                billing_type,

                consultation_charge,

                bed_days,

                bed_daily_charge,

                bed_charge,

                medicine_charge,

                treatment_charge,

                other_charge,

                subtotal,

                discount_amount,

                total_amount,

                paid_amount,

                balance_amount,

                payment_status,

                notes

            )

            VALUES (

                ?, ?, ?, ?, ?, ?,

                ?, ?, ?, ?, ?, ?,

                ?, ?, ?, ?, ?, ?

            )

        """, (

            bill_id,

            doctor_id,

            admission_id,

            billing_type,

            calculation["consultation_charge"],

            calculation["bed_days"],

            calculation["bed_daily_charge"],

            calculation["bed_charge"],

            calculation["medicine_charge"],

            calculation["treatment_charge"],

            calculation["other_charge"],

            calculation["subtotal"],

            calculation["discount_amount"],

            calculation["total_amount"],

            calculation["paid_amount"],

            calculation["balance_amount"],

            calculation["payment_status"],

            notes

        ))

        # ==================================
        # AUTOMATIC INITIAL PAYMENT HISTORY
        # ==================================

        if calculation["paid_amount"] > 0:

            insert_payment_transaction(

                connection=connection,

                bill_id=bill_id,

                amount=calculation["paid_amount"],

                payment_method=payment_method,

                transaction_type="Initial Payment",

                notes="Payment received during bill generation."

            )

        # ==================================
        # SAVE BILL AND PAYMENT TOGETHER
        # ==================================

        connection.commit()

        return True, f"BILL-{bill_id:04d}"

    except Exception as error:

        connection.rollback()

        return False, str(error)

    finally:

        connection.close()


# ==========================================
# GET ALL BILLS
# ==========================================

def get_all_bills(
    search="",
    status="All",
    billing_type="All"
):

    connection = get_connection()

    try:

        query = """

            SELECT

                b.bill_id,

                b.patient_id,

                p.full_name AS patient_name,

                b.description,

                b.bill_date,

                b.payment_method,

                bd.billing_type,

                bd.admission_id,

                bd.total_amount,

                bd.paid_amount,

                bd.balance_amount,

                bd.payment_status

            FROM bills b

            JOIN patients p
                ON b.patient_id = p.patient_id

            JOIN bill_details bd
                ON b.bill_id = bd.bill_id

            WHERE 1 = 1

        """

        parameters = []

        if search:

            keyword = f"%{search.strip()}%"

            query += """

                AND (

                    p.full_name LIKE ?

                    OR b.description LIKE ?

                    OR printf(
                        'BILL-%04d',
                        b.bill_id
                    ) LIKE ?

                )

            """

            parameters.extend([

                keyword,

                keyword,

                keyword

            ])

        if status != "All":

            query += " AND bd.payment_status = ?"

            parameters.append(status)

        if billing_type != "All":

            query += " AND bd.billing_type = ?"

            parameters.append(billing_type)

        query += " ORDER BY b.bill_id DESC"

        return connection.execute(

            query,

            parameters

        ).fetchall()

    finally:

        connection.close()


# ==========================================
# GET SINGLE BILL
# ==========================================

def get_bill(bill_id):

    connection = get_connection()

    try:

        return connection.execute("""

            SELECT

                b.bill_id,

                b.patient_id,

                b.description,

                b.bill_date,

                b.payment_method,

                p.full_name AS patient_name,

                p.phone,

                d.full_name AS doctor_name,

                bd.*

            FROM bills b

            JOIN patients p
                ON b.patient_id = p.patient_id

            JOIN bill_details bd
                ON b.bill_id = bd.bill_id

            LEFT JOIN doctors d
                ON bd.doctor_id = d.doctor_id

            WHERE b.bill_id = ?

        """, (bill_id,)).fetchone()

    finally:

        connection.close()


# ==========================================
# RECORD ADDITIONAL PAYMENT
# ==========================================

def record_payment(
    bill_id,
    payment_amount,
    payment_method
):

    try:

        amount = money(
            payment_amount
        )

        if amount <= 0:

            return False, "Payment must be greater than zero."

        if payment_method not in VALID_PAYMENT_METHODS:

            return False, "Select a valid payment method."

    except ValueError as error:

        return False, str(error)

    connection = get_connection()

    try:

        connection.execute(
            "BEGIN IMMEDIATE"
        )

        # ==================================
        # GET EXISTING BILL
        # ==================================

        bill = connection.execute("""

            SELECT

                total_amount,

                paid_amount,

                balance_amount,

                payment_status

            FROM bill_details

            WHERE bill_id = ?

        """, (bill_id,)).fetchone()

        if not bill:

            raise ValueError(
                "Bill does not exist."
            )

        if bill["payment_status"] == "Paid":

            raise ValueError(
                "Bill is already fully paid."
            )

        # ==================================
        # VALIDATE OUTSTANDING AMOUNT
        # ==================================

        balance = money(
            bill["balance_amount"]
        )

        if amount > balance:

            raise ValueError(
                "Payment exceeds outstanding balance."
            )

        new_paid = money(

            bill["paid_amount"]

        ) + amount

        new_balance = money(

            bill["total_amount"]

        ) - new_paid

        if new_balance < 0:

            raise ValueError(
                "Payment exceeds total bill amount."
            )

        new_status = (

            "Paid"

            if new_balance == 0

            else "Partial"

        )

        legacy_status = (

            "Paid"

            if new_status == "Paid"

            else "Pending"

        )

        # ==================================
        # UPDATE DETAILED BILL
        # ==================================

        connection.execute("""

            UPDATE bill_details

            SET

                paid_amount = ?,

                balance_amount = ?,

                payment_status = ?

            WHERE bill_id = ?

        """, (

            float(new_paid),

            float(new_balance),

            new_status,

            bill_id

        ))

        # ==================================
        # UPDATE MAIN BILL
        # ==================================

        connection.execute("""

            UPDATE bills

            SET

                payment_status = ?,

                payment_method = ?

            WHERE bill_id = ?

        """, (

            legacy_status,

            payment_method,

            bill_id

        ))

        # ==================================
        # SAVE ADDITIONAL PAYMENT HISTORY
        # ==================================

        insert_payment_transaction(

            connection=connection,

            bill_id=bill_id,

            amount=amount,

            payment_method=payment_method,

            transaction_type="Additional Payment",

            notes="Additional payment received against bill."

        )

        # ==================================
        # COMMIT BILL AND PAYMENT TOGETHER
        # ==================================

        connection.commit()

        return True, "Payment recorded successfully."

    except Exception as error:

        connection.rollback()

        return False, str(error)

    finally:

        connection.close()


# ==========================================
# GET ALL PAYMENT TRANSACTIONS
# ==========================================

def get_payment_history(
    search="",
    payment_method="All",
    transaction_type="All",
    start_date=None,
    end_date=None
):

    connection = get_connection()

    try:

        query = """

            SELECT

                pt.transaction_id,

                pt.bill_id,

                b.patient_id,

                p.full_name AS patient_name,

                pt.amount,

                pt.payment_method,

                pt.transaction_type,

                pt.payment_date,

                pt.notes,

                pt.created_at,

                bd.billing_type,

                bd.total_amount,

                bd.paid_amount,

                bd.balance_amount,

                bd.payment_status

            FROM payment_transactions pt

            JOIN bills b
                ON pt.bill_id = b.bill_id

            JOIN patients p
                ON b.patient_id = p.patient_id

            JOIN bill_details bd
                ON pt.bill_id = bd.bill_id

            WHERE 1 = 1

        """

        parameters = []

        # ==================================
        # SEARCH TRANSACTION OR PATIENT
        # ==================================

        if search:

            keyword = f"%{search.strip()}%"

            query += """

                AND (

                    p.full_name LIKE ?

                    OR printf(
                        'TXN-%04d',
                        pt.transaction_id
                    ) LIKE ?

                    OR printf(
                        'BILL-%04d',
                        pt.bill_id
                    ) LIKE ?

                    OR pt.payment_method LIKE ?

                )

            """

            parameters.extend([

                keyword,

                keyword,

                keyword,

                keyword

            ])

        # ==================================
        # PAYMENT METHOD FILTER
        # ==================================

        if payment_method != "All":

            query += " AND pt.payment_method = ?"

            parameters.append(
                payment_method
            )

        # ==================================
        # TRANSACTION TYPE FILTER
        # ==================================

        if transaction_type != "All":

            query += " AND pt.transaction_type = ?"

            parameters.append(
                transaction_type
            )

        # ==================================
        # DATE RANGE VALIDATION
        # ==================================

        if start_date:

            start_date = date.fromisoformat(
                start_date
            ).isoformat()

        if end_date:

            end_date = date.fromisoformat(
                end_date
            ).isoformat()

        if start_date and end_date:

            if start_date > end_date:

                raise ValueError(
                    "Start date cannot be after end date."
                )

        # ==================================
        # START DATE FILTER
        # ==================================

        if start_date:

            query += """

                AND date(pt.payment_date) >= ?

            """

            parameters.append(start_date)

        # ==================================
        # END DATE FILTER
        # ==================================

        if end_date:

            query += """

                AND date(pt.payment_date) <= ?

            """

            parameters.append(end_date)

        query += """

            ORDER BY

                pt.payment_date DESC,

                pt.transaction_id DESC

        """

        return connection.execute(

            query,

            parameters

        ).fetchall()

    finally:

        connection.close()


# ==========================================
# GET PAYMENT HISTORY OF A PARTICULAR BILL
# ==========================================

def get_bill_payment_history(bill_id):

    connection = get_connection()

    try:

        return connection.execute("""

            SELECT

                pt.transaction_id,

                pt.bill_id,

                pt.amount,

                pt.payment_method,

                pt.transaction_type,

                pt.payment_date,

                pt.notes,

                pt.created_at

            FROM payment_transactions pt

            WHERE pt.bill_id = ?

            ORDER BY

                pt.payment_date DESC,

                pt.transaction_id DESC

        """, (bill_id,)).fetchall()

    finally:

        connection.close()


# ==========================================
# GET PARTICULAR BILL PAYMENT SUMMARY
# ==========================================

def get_bill_payment_summary(bill_id):

    connection = get_connection()

    try:

        result = connection.execute("""

            SELECT

                bd.bill_id,

                bd.total_amount,

                bd.paid_amount,

                bd.balance_amount,

                bd.payment_status,

                COUNT(
                    pt.transaction_id
                ) AS transaction_count,

                COALESCE(
                    SUM(pt.amount),
                    0
                ) AS recorded_payments

            FROM bill_details bd

            LEFT JOIN payment_transactions pt
                ON bd.bill_id = pt.bill_id

            WHERE bd.bill_id = ?

            GROUP BY bd.bill_id

        """, (bill_id,)).fetchone()

        if not result:

            return None

        summary = dict(result)

        total_paid = money(
            summary["paid_amount"]
        )

        recorded_payments = money(
            summary["recorded_payments"]
        )

        opening_balance = (
            total_paid - recorded_payments
        )

        summary["opening_paid_balance"] = float(
            opening_balance
        )

        summary["history_consistent"] = (
            opening_balance >= 0
        )

        return summary

    finally:

        connection.close()


# ==========================================
# GET COMPLETE PAYMENT SUMMARY
# ==========================================

def get_payment_summary():

    connection = get_connection()

    try:

        # Use one consistent read snapshot.

        connection.execute("BEGIN")

        # ==================================
        # RECORDED TRANSACTION TOTALS
        # ==================================

        result = connection.execute("""

            SELECT

                COUNT(*) AS total_transactions,

                COALESCE(
                    SUM(amount),
                    0
                ) AS recorded_payments,

                COALESCE(

                    SUM(

                        CASE

                            WHEN payment_method = 'Cash'

                            THEN amount

                            ELSE 0

                        END

                    ),

                    0

                ) AS cash_payments,

                COALESCE(

                    SUM(

                        CASE

                            WHEN payment_method = 'UPI'

                            THEN amount

                            ELSE 0

                        END

                    ),

                    0

                ) AS upi_payments,

                COALESCE(

                    SUM(

                        CASE

                            WHEN payment_method = 'Card'

                            THEN amount

                            ELSE 0

                        END

                    ),

                    0

                ) AS card_payments,

                COALESCE(

                    SUM(

                        CASE

                            WHEN payment_method = 'Bank Transfer'

                            THEN amount

                            ELSE 0

                        END

                    ),

                    0

                ) AS bank_transfer_payments,

                COUNT(

                    CASE

                        WHEN transaction_type = 'Initial Payment'

                        THEN 1

                    END

                ) AS initial_transactions,

                COUNT(

                    CASE

                        WHEN transaction_type = 'Additional Payment'

                        THEN 1

                    END

                ) AS additional_transactions

            FROM payment_transactions

        """).fetchone()

        summary = dict(result)

        # ==================================
        # EXISTING BILLING TOTALS
        # ==================================

        billing = connection.execute("""

            SELECT

                COALESCE(
                    SUM(total_amount),
                    0
                ) AS total_billed,

                COALESCE(
                    SUM(paid_amount),
                    0
                ) AS total_collected,

                COALESCE(
                    SUM(balance_amount),
                    0
                ) AS outstanding_amount

            FROM bill_details

        """).fetchone()

        summary.update(
            dict(billing)
        )

        # ==================================
        # OPENING PAID BALANCE
        # ==================================

        total_collected = money(

            summary["total_collected"]

        )

        recorded_payments = money(

            summary["recorded_payments"]

        )

        opening_balance = (
            total_collected - recorded_payments
        )

        summary["opening_paid_balance"] = float(
            opening_balance
        )

        # ==================================
        # CHECK PER-BILL HISTORY CONSISTENCY
        # ==================================

        inconsistent_bills = connection.execute("""

            SELECT COUNT(*)

            FROM (

                SELECT

                    bd.bill_id

                FROM bill_details bd

                LEFT JOIN payment_transactions pt
                    ON bd.bill_id = pt.bill_id

                GROUP BY bd.bill_id

                HAVING

                    ROUND(
                        COALESCE(SUM(pt.amount), 0),
                        2
                    )

                    >

                    ROUND(bd.paid_amount, 2)

            )

        """).fetchone()[0]

        summary["inconsistent_bills"] = (
            inconsistent_bills
        )

        summary["history_consistent"] = (

            opening_balance >= 0

            and inconsistent_bills == 0

        )

        connection.commit()

        return summary

    finally:

        connection.close()


# ==========================================
# BILLING DASHBOARD STATISTICS
# ==========================================

def get_billing_statistics():

    connection = get_connection()

    try:

        result = connection.execute("""

            SELECT

                COUNT(*) AS total_bills,

                COALESCE(
                    SUM(total_amount),
                    0
                ) AS total_revenue,

                COALESCE(
                    SUM(paid_amount),
                    0
                ) AS total_collected,

                COALESCE(
                    SUM(balance_amount),
                    0
                ) AS total_pending,

                COUNT(

                    CASE

                        WHEN payment_status = 'Paid'

                        THEN 1

                    END

                ) AS paid_bills,

                COUNT(

                    CASE

                        WHEN payment_status = 'Pending'

                        THEN 1

                    END

                ) AS pending_bills,

                COUNT(

                    CASE

                        WHEN payment_status = 'Partial'

                        THEN 1

                    END

                ) AS partial_bills

            FROM bill_details

        """).fetchone()

        return dict(result)

    finally:

        connection.close()