import sqlite3
import unittest
from datetime import datetime, timedelta
from unittest.mock import patch

from services import appointment_service


class AppointmentCompletionTest(unittest.TestCase):

    def test_valid_appointment_completion(self):

        connection = sqlite3.connect(":memory:")
        connection.row_factory = sqlite3.Row

        self.addCleanup(connection.close)

        connection.execute("""
            CREATE TABLE appointments (
                appointment_id INTEGER PRIMARY KEY,
                appointment_date TEXT NOT NULL,
                appointment_time TEXT NOT NULL,
                status TEXT NOT NULL
            )
        """)

        past_time = datetime.now() - timedelta(hours=2)

        connection.execute("""
            INSERT INTO appointments (
                appointment_id,
                appointment_date,
                appointment_time,
                status
            )
            VALUES (?, ?, ?, ?)
        """, (
            1,
            past_time.strftime("%Y-%m-%d"),
            past_time.strftime("%H:%M"),
            "Scheduled"
        ))

        connection.commit()

        with patch.object(
            appointment_service,
            "get_connection",
            return_value=connection
        ), patch.object(
            sqlite3,
            "connect",
            wraps=sqlite3.connect
        ):

            result = appointment_service.complete_appointment(1)

            self.assertTrue(result)

        print("Valid appointment completion: PASS")


if __name__ == "__main__":
    unittest.main()