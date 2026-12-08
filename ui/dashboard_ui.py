import customtkinter as ctk

from datetime import datetime
from database import get_connection


class DashboardFrame(ctk.CTkScrollableFrame):

    def __init__(self, parent):
        super().__init__(
            parent,
            fg_color="transparent"
        )

        for column in range(4):
            self.grid_columnconfigure(
                column,
                weight=1,
                uniform="cards"
            )

        self.create_dashboard()

    # ==========================================
    # DATABASE STATISTICS
    # ==========================================

    def get_statistics(self):

        connection = get_connection()

        try:

            statistics = {
                "patients": connection.execute(
                    "SELECT COUNT(*) FROM patients"
                ).fetchone()[0],

                "doctors": connection.execute(
                    "SELECT COUNT(*) FROM doctors"
                ).fetchone()[0],

                "appointments": connection.execute(
                    """
                    SELECT COUNT(*)
                    FROM appointments
                    WHERE status = 'Scheduled'
                    """
                ).fetchone()[0],

                "beds": connection.execute(
                    """
                    SELECT COUNT(*)
                    FROM beds
                    WHERE status = 'Available'
                    """
                ).fetchone()[0]
            }

            return statistics

        finally:

            connection.close()

    # ==========================================
    # DASHBOARD LAYOUT
    # ==========================================

    def create_dashboard(self):

        statistics = self.get_statistics()

        ctk.CTkLabel(
            self,
            text="Welcome to Hospital Management System",
            font=("Arial", 25, "bold")
        ).grid(
            row=0,
            column=0,
            columnspan=4,
            sticky="w",
            padx=10,
            pady=(10, 5)
        )

        current_date = datetime.now().strftime(
            "%A, %d %B %Y"
        )

        ctk.CTkLabel(
            self,
            text=current_date,
            font=("Arial", 14),
            text_color="#64748B"
        ).grid(
            row=1,
            column=0,
            columnspan=4,
            sticky="w",
            padx=10,
            pady=(0, 25)
        )

        cards = [
            (
                "Total Patients",
                statistics["patients"],
                "#2563EB"
            ),
            (
                "Total Doctors",
                statistics["doctors"],
                "#16A34A"
            ),
            (
                "Scheduled Appointments",
                statistics["appointments"],
                "#D97706"
            ),
            (
                "Available Beds",
                statistics["beds"],
                "#0891B2"
            )
        ]

        for column, (title, value, color) in enumerate(cards):

            self.create_stat_card(
                title,
                value,
                color,
                column
            )

        overview = ctk.CTkFrame(
            self,
            corner_radius=15
        )

        overview.grid(
            row=3,
            column=0,
            columnspan=4,
            sticky="ew",
            padx=10,
            pady=25
        )

        ctk.CTkLabel(
            overview,
            text="Hospital Overview",
            font=("Arial", 22, "bold")
        ).pack(
            anchor="w",
            padx=25,
            pady=(25, 10)
        )

        ctk.CTkLabel(
            overview,
            text=(
                "Manage patients, doctors, appointments, "
                "admissions, billing and medical records "
                "from a centralized application."
            ),
            font=("Arial", 15),
            wraplength=750,
            justify="left"
        ).pack(
            anchor="w",
            padx=25,
            pady=(0, 25)
        )

        quality_frame = ctk.CTkFrame(
            self,
            corner_radius=15
        )

        quality_frame.grid(
            row=4,
            column=0,
            columnspan=4,
            sticky="ew",
            padx=10,
            pady=10
        )

        ctk.CTkLabel(
            quality_frame,
            text="Q03 - Improve Usability",
            font=("Arial", 22, "bold")
        ).pack(
            anchor="w",
            padx=25,
            pady=(20, 15)
        )

        features = [
            "Dark Mode",
            "Custom Themes",
            "Dashboard Overview",
            "Search & Filters",
            "Calendar"
        ]

        for feature in features:

            ctk.CTkLabel(
                quality_frame,
                text=feature,
                font=("Arial", 15)
            ).pack(
                anchor="w",
                padx=30,
                pady=7
            )

    # ==========================================
    # STATISTICS CARD
    # ==========================================

    def create_stat_card(
        self,
        title,
        value,
        color,
        column
    ):

        card = ctk.CTkFrame(
            self,
            height=145,
            corner_radius=15,
            fg_color=color
        )

        card.grid(
            row=2,
            column=column,
            sticky="nsew",
            padx=8,
            pady=10
        )

        card.grid_propagate(False)
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card,
            text=title,
            font=("Arial", 14, "bold"),
            text_color="white",
            wraplength=160
        ).grid(
            row=0,
            column=0,
            padx=10,
            pady=(18, 5)
        )

        ctk.CTkLabel(
            card,
            text=str(value),
            font=("Arial", 38, "bold"),
            text_color="white"
        ).grid(
            row=1,
            column=0,
            pady=10
        )