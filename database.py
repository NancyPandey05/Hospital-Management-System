import sqlite3

from config import DATABASE_PATH


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_connection():
    connection = sqlite3.connect(
        DATABASE_PATH,
        timeout=10
    )

    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# ==========================================
# DATABASE INITIALIZATION
# ==========================================

def initialize_database():

    connection = get_connection()

    try:

        connection.executescript("""

        -- ==================================
        -- PATIENTS
        -- ==================================

        CREATE TABLE IF NOT EXISTS patients (

            patient_id INTEGER PRIMARY KEY AUTOINCREMENT,

            full_name TEXT NOT NULL,

            date_of_birth TEXT NOT NULL,

            gender TEXT NOT NULL,

            blood_group TEXT,

            phone TEXT NOT NULL,

            email TEXT,

            address TEXT,

            emergency_contact TEXT,

            created_at TEXT DEFAULT CURRENT_TIMESTAMP

        );


        -- ==================================
        -- DOCTORS
        -- ==================================

        CREATE TABLE IF NOT EXISTS doctors (

            doctor_id INTEGER PRIMARY KEY AUTOINCREMENT,

            full_name TEXT NOT NULL,

            specialization TEXT NOT NULL,

            qualification TEXT,

            phone TEXT NOT NULL,

            email TEXT,

            consultation_fee REAL NOT NULL DEFAULT 0
                CHECK (consultation_fee >= 0),

            status TEXT NOT NULL DEFAULT 'Available'
                CHECK (
                    status IN (
                        'Available',
                        'Unavailable'
                    )
                ),

            created_at TEXT DEFAULT CURRENT_TIMESTAMP

        );


        -- ==================================
        -- APPOINTMENTS
        -- ==================================

        CREATE TABLE IF NOT EXISTS appointments (

            appointment_id INTEGER PRIMARY KEY AUTOINCREMENT,

            patient_id INTEGER NOT NULL,

            doctor_id INTEGER NOT NULL,

            appointment_date TEXT NOT NULL,

            appointment_time TEXT NOT NULL,

            reason TEXT,

            status TEXT NOT NULL DEFAULT 'Scheduled'
                CHECK (
                    status IN (
                        'Scheduled',
                        'Completed',
                        'Cancelled'
                    )
                ),

            created_at TEXT DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (patient_id)
                REFERENCES patients(patient_id)
                ON DELETE RESTRICT,

            FOREIGN KEY (doctor_id)
                REFERENCES doctors(doctor_id)
                ON DELETE RESTRICT

        );


        -- ==================================
        -- HOSPITAL BEDS
        -- ==================================

        CREATE TABLE IF NOT EXISTS beds (

            bed_id INTEGER PRIMARY KEY AUTOINCREMENT,

            bed_number TEXT NOT NULL UNIQUE,

            ward_name TEXT NOT NULL,

            bed_type TEXT NOT NULL DEFAULT 'General',

            daily_charge REAL NOT NULL DEFAULT 0
                CHECK (daily_charge >= 0),

            status TEXT NOT NULL DEFAULT 'Available'
                CHECK (
                    status IN (
                        'Available',
                        'Occupied',
                        'Maintenance'
                    )
                )

        );


        -- ==================================
        -- ADMISSIONS
        -- ==================================

        CREATE TABLE IF NOT EXISTS admissions (

            admission_id INTEGER PRIMARY KEY AUTOINCREMENT,

            patient_id INTEGER NOT NULL,

            doctor_id INTEGER NOT NULL,

            bed_id INTEGER NOT NULL,

            admission_date TEXT NOT NULL,

            discharge_date TEXT,

            admission_reason TEXT,

            status TEXT NOT NULL DEFAULT 'Admitted'
                CHECK (
                    status IN (
                        'Admitted',
                        'Discharged'
                    )
                ),

            FOREIGN KEY (patient_id)
                REFERENCES patients(patient_id)
                ON DELETE RESTRICT,

            FOREIGN KEY (doctor_id)
                REFERENCES doctors(doctor_id)
                ON DELETE RESTRICT,

            FOREIGN KEY (bed_id)
                REFERENCES beds(bed_id)
                ON DELETE RESTRICT

        );


        -- ==================================
        -- BILLING
        -- ==================================

        CREATE TABLE IF NOT EXISTS bills (

            bill_id INTEGER PRIMARY KEY AUTOINCREMENT,

            patient_id INTEGER NOT NULL,

            description TEXT NOT NULL,

            amount REAL NOT NULL
                CHECK (amount >= 0),

            bill_date TEXT NOT NULL,

            payment_status TEXT NOT NULL DEFAULT 'Pending'
                CHECK (
                    payment_status IN (
                        'Pending',
                        'Paid'
                    )
                ),

            payment_method TEXT,

            created_at TEXT DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (patient_id)
                REFERENCES patients(patient_id)
                ON DELETE RESTRICT

        );


        -- ==================================
        -- MEDICAL RECORDS
        -- ==================================

        CREATE TABLE IF NOT EXISTS medical_records (

            record_id INTEGER PRIMARY KEY AUTOINCREMENT,

            patient_id INTEGER NOT NULL,

            doctor_id INTEGER NOT NULL,

            diagnosis TEXT NOT NULL,

            treatment TEXT,

            prescription TEXT,

            notes TEXT,

            record_date TEXT NOT NULL,

            FOREIGN KEY (patient_id)
                REFERENCES patients(patient_id)
                ON DELETE RESTRICT,

            FOREIGN KEY (doctor_id)
                REFERENCES doctors(doctor_id)
                ON DELETE RESTRICT

        );


        -- ==================================
        -- APPLICATION SETTINGS
        -- ==================================

        CREATE TABLE IF NOT EXISTS settings (

            setting_key TEXT PRIMARY KEY,

            setting_value TEXT NOT NULL

        );


        -- ==================================
        -- PREVENT DOUBLE BOOKING
        -- ==================================

        CREATE UNIQUE INDEX IF NOT EXISTS
            unique_doctor_appointment

        ON appointments (
            doctor_id,
            appointment_date,
            appointment_time
        )

        WHERE status = 'Scheduled';


        CREATE UNIQUE INDEX IF NOT EXISTS
            unique_active_bed

        ON admissions (bed_id)

        WHERE status = 'Admitted';


        CREATE UNIQUE INDEX IF NOT EXISTS
            unique_active_patient_admission

        ON admissions (patient_id)

        WHERE status = 'Admitted';


        -- ==================================
        -- DEFAULT SETTINGS
        -- ==================================

        INSERT OR IGNORE INTO settings
        VALUES ('appearance_mode', 'Light');

        INSERT OR IGNORE INTO settings
        VALUES ('color_theme', 'blue');

        """)

        connection.commit()

        print("Database initialized successfully.")

    except sqlite3.Error as error:

        connection.rollback()

        print(f"Database error: {error}")

        raise

    finally:

        connection.close()


# ==========================================
# DIRECT DATABASE TEST
# ==========================================

if __name__ == "__main__":

    initialize_database()

    print(f"Database location: {DATABASE_PATH}")