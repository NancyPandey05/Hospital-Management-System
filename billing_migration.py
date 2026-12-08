from database import get_connection


# ==========================================
# BILLING DATABASE MIGRATION
# ==========================================

def migrate_billing_database():

    connection = get_connection()

    try:

        connection.executescript("""

        BEGIN IMMEDIATE;

        -- ==================================
        -- BILL DETAILS TABLE
        -- ==================================

        CREATE TABLE IF NOT EXISTS bill_details (

            detail_id INTEGER PRIMARY KEY AUTOINCREMENT,

            bill_id INTEGER NOT NULL UNIQUE,

            doctor_id INTEGER,

            admission_id INTEGER,

            billing_type TEXT NOT NULL DEFAULT 'OPD'
                CHECK (
                    billing_type IN ('OPD', 'IPD')
                ),

            consultation_charge REAL NOT NULL DEFAULT 0
                CHECK (consultation_charge >= 0),

            bed_days INTEGER NOT NULL DEFAULT 0
                CHECK (bed_days >= 0),

            bed_daily_charge REAL NOT NULL DEFAULT 0
                CHECK (bed_daily_charge >= 0),

            bed_charge REAL NOT NULL DEFAULT 0
                CHECK (bed_charge >= 0),

            medicine_charge REAL NOT NULL DEFAULT 0
                CHECK (medicine_charge >= 0),

            treatment_charge REAL NOT NULL DEFAULT 0
                CHECK (treatment_charge >= 0),

            other_charge REAL NOT NULL DEFAULT 0
                CHECK (other_charge >= 0),

            subtotal REAL NOT NULL DEFAULT 0
                CHECK (subtotal >= 0),

            discount_amount REAL NOT NULL DEFAULT 0
                CHECK (
                    discount_amount >= 0
                    AND discount_amount <= subtotal
                ),

            total_amount REAL NOT NULL DEFAULT 0
                CHECK (total_amount >= 0),

            paid_amount REAL NOT NULL DEFAULT 0
                CHECK (
                    paid_amount >= 0
                    AND paid_amount <= total_amount
                ),

            balance_amount REAL NOT NULL DEFAULT 0
                CHECK (balance_amount >= 0),

            payment_status TEXT NOT NULL DEFAULT 'Pending'
                CHECK (
                    payment_status IN (
                        'Pending',
                        'Partial',
                        'Paid'
                    )
                ),

            notes TEXT,

            created_at TEXT DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (bill_id)
                REFERENCES bills(bill_id)
                ON DELETE CASCADE,

            FOREIGN KEY (doctor_id)
                REFERENCES doctors(doctor_id)
                ON DELETE RESTRICT,

            FOREIGN KEY (admission_id)
                REFERENCES admissions(admission_id)
                ON DELETE RESTRICT

        );


        -- ==================================
        -- BILL DETAILS INDEXES
        -- ==================================

        CREATE INDEX IF NOT EXISTS idx_bill_details_status

        ON bill_details (payment_status);


        CREATE INDEX IF NOT EXISTS idx_bill_details_admission

        ON bill_details (admission_id);


        -- ==================================
        -- PAYMENT TRANSACTION HISTORY
        -- ==================================

        CREATE TABLE IF NOT EXISTS payment_transactions (

            transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,

            bill_id INTEGER NOT NULL,

            amount REAL NOT NULL
                CHECK (amount > 0),

            payment_method TEXT NOT NULL
                CHECK (
                    payment_method IN (
                        'Cash',
                        'UPI',
                        'Card',
                        'Bank Transfer'
                    )
                ),

            transaction_type TEXT NOT NULL
                CHECK (
                    transaction_type IN (
                        'Initial Payment',
                        'Additional Payment'
                    )
                ),

            payment_date TEXT NOT NULL
                DEFAULT (
                    datetime('now', 'localtime')
                ),

            notes TEXT,

            created_at TEXT NOT NULL
                DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (bill_id)
                REFERENCES bills(bill_id)
                ON DELETE RESTRICT

        );


        -- ==================================
        -- PAYMENT TRANSACTION INDEXES
        -- ==================================

        CREATE INDEX IF NOT EXISTS
            idx_payment_transactions_bill

        ON payment_transactions (bill_id);


        CREATE INDEX IF NOT EXISTS
            idx_payment_transactions_date

        ON payment_transactions (payment_date);


        CREATE INDEX IF NOT EXISTS
            idx_payment_transactions_method

        ON payment_transactions (payment_method);


        CREATE INDEX IF NOT EXISTS
            idx_payment_transactions_type

        ON payment_transactions (transaction_type);


        CREATE UNIQUE INDEX IF NOT EXISTS
            idx_unique_initial_payment

        ON payment_transactions (bill_id)

        WHERE transaction_type = 'Initial Payment';

        """)

        # ======================================
        # DATABASE VERIFICATION BEFORE COMMIT
        # ======================================

        integrity = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        violations = connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        if integrity != "ok":

            raise RuntimeError(
                f"Database integrity check failed: {integrity}"
            )

        if violations:

            raise RuntimeError(
                f"Foreign key violations found: {len(violations)}"
            )

        connection.commit()

        # ======================================
        # MIGRATION SUCCESS REPORT
        # ======================================

        print("=" * 60)
        print("BILLING DATABASE MIGRATION SUCCESSFUL")
        print("=" * 60)

        # ======================================
        # BILL DETAILS TABLE VERIFICATION
        # ======================================

        bill_columns = connection.execute(
            "PRAGMA table_info(bill_details)"
        ).fetchall()

        print("\nBill Details Table Columns:\n")

        for column in bill_columns:

            print(
                f"{column['name']:<25}"
                f"{column['type']}"
            )

        print(
            f"\nTotal bill details columns: {len(bill_columns)}"
        )

        # ======================================
        # PAYMENT TRANSACTION TABLE VERIFICATION
        # ======================================

        payment_columns = connection.execute(
            "PRAGMA table_info(payment_transactions)"
        ).fetchall()

        print("\nPayment Transaction Table Columns:\n")

        for column in payment_columns:

            print(
                f"{column['name']:<25}"
                f"{column['type']}"
            )

        print(
            f"\nTotal payment transaction columns: "
            f"{len(payment_columns)}"
        )

        # ======================================
        # EXISTING BILL RECORDS
        # ======================================

        total_bills = connection.execute("""

            SELECT COUNT(*)

            FROM bills

        """).fetchone()[0]

        # ======================================
        # EXISTING PAYMENT TRANSACTIONS
        # ======================================

        total_transactions = connection.execute("""

            SELECT COUNT(*)

            FROM payment_transactions

        """).fetchone()[0]

        # ======================================
        # EXISTING BILLING AMOUNTS
        # ======================================

        billing_summary = connection.execute("""

            SELECT

                COALESCE(
                    SUM(total_amount), 0
                ) AS total_billed,

                COALESCE(
                    SUM(paid_amount), 0
                ) AS total_paid,

                COALESCE(
                    SUM(balance_amount), 0
                ) AS total_balance

            FROM bill_details

        """).fetchone()

        # ======================================
        # FINAL DATABASE REPORT
        # ======================================

        print("\n" + "=" * 60)

        print("DATABASE VERIFICATION REPORT")

        print("=" * 60)

        print(f"Existing bills: {total_bills}")

        print(
            f"Payment transactions: {total_transactions}"
        )

        print(
            f"Total billed amount: "
            f"{billing_summary['total_billed']:,.2f}"
        )

        print(
            f"Total paid amount: "
            f"{billing_summary['total_paid']:,.2f}"
        )

        print(
            f"Outstanding amount: "
            f"{billing_summary['total_balance']:,.2f}"
        )

        print(f"Database integrity: {integrity}")

        print(
            f"Foreign key violations: {len(violations)}"
        )

        print("=" * 60)

    except Exception as error:

        connection.rollback()

        print(f"Migration failed: {error}")

        raise

    finally:

        connection.close()


# ==========================================
# DIRECT MIGRATION EXECUTION
# ==========================================

if __name__ == "__main__":

    migrate_billing_database()