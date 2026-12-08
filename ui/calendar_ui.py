import calendar
import customtkinter as ctk

from datetime import date
from tkinter import ttk, messagebox

from services.calendar_service import (
    get_monthly_event_map,
    get_calendar_statistics,
    get_daily_events
)


# ==========================================
# CALENDAR MANAGEMENT
# ==========================================

class CalendarManagementFrame(ctk.CTkFrame):

    def __init__(self, master):

        super().__init__(
            master,
            fg_color="transparent"
        )

        today = date.today()

        self.current_year = today.year
        self.current_month = today.month
        self.selected_date = today

        self.event_map = {}
        self.stat_labels = {}
        self.daily_event_records = {}

        self.create_header()
        self.create_statistics()
        self.create_main_content()

        self.refresh_calendar()

    # ==========================================
    # HEADER
    # ==========================================

    def create_header(self):

        header = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        header.pack(
            fill="x",
            padx=15,
            pady=(5, 15)
        )

        ctk.CTkLabel(
            header,
            text="Hospital Activity Calendar",
            font=("Arial", 28, "bold")
        ).pack(
            side="left"
        )

        ctk.CTkButton(
            header,
            text="Refresh Calendar",
            width=140,
            command=self.refresh_calendar
        ).pack(
            side="right"
        )

    # ==========================================
    # STATISTICS CARDS
    # ==========================================

    def create_statistics(self):

        container = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        container.pack(
            fill="x",
            padx=15,
            pady=(0, 15)
        )

        cards = [
            ("Total Events", "#2563EB"),
            ("Appointments", "#7C3AED"),
            ("Admissions", "#D97706"),
            ("Discharges", "#16A34A")
        ]

        for index, (title, color) in enumerate(cards):

            container.grid_columnconfigure(
                index,
                weight=1,
                uniform="cards"
            )

            card = ctk.CTkFrame(
                container,
                fg_color=color,
                corner_radius=12
            )

            card.grid(
                row=0,
                column=index,
                sticky="ew",
                padx=5
            )

            ctk.CTkLabel(
                card,
                text=title,
                font=("Arial", 15, "bold"),
                text_color="white"
            ).pack(
                pady=(12, 4)
            )

            value = ctk.CTkLabel(
                card,
                text="0",
                font=("Arial", 28, "bold"),
                text_color="white"
            )

            value.pack(
                pady=(0, 12)
            )

            self.stat_labels[title] = value

    # ==========================================
    # MAIN CONTENT
    # ==========================================

    def create_main_content(self):

        self.content = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent"
        )

        self.content.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=5
        )

        self.create_calendar_panel()
        self.create_event_panel()

    # ==========================================
    # CALENDAR PANEL
    # ==========================================

    def create_calendar_panel(self):

        panel = ctk.CTkFrame(
            self.content,
            corner_radius=12
        )

        panel.pack(
            fill="x",
            padx=5,
            pady=5
        )

        navigation = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        navigation.pack(
            fill="x",
            padx=15,
            pady=15
        )

        ctk.CTkButton(
            navigation,
            text="< Previous",
            width=100,
            command=self.previous_month
        ).pack(
            side="left"
        )

        ctk.CTkButton(
            navigation,
            text="Next >",
            width=100,
            command=self.next_month
        ).pack(
            side="right"
        )

        ctk.CTkButton(
            navigation,
            text="Today",
            width=80,
            fg_color="#16A34A",
            hover_color="#15803D",
            command=self.go_to_today
        ).pack(
            side="right",
            padx=10
        )

        self.month_label = ctk.CTkLabel(
            navigation,
            text="",
            font=("Arial", 24, "bold")
        )

        self.month_label.pack(
            expand=True
        )

        # WEEKDAY HEADINGS

        weekdays = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        weekdays.pack(
            fill="x",
            padx=12,
            pady=5
        )

        day_names = [
            "Mon",
            "Tue",
            "Wed",
            "Thu",
            "Fri",
            "Sat",
            "Sun"
        ]

        for column, name in enumerate(day_names):

            weekdays.grid_columnconfigure(
                column,
                weight=1,
                uniform="week"
            )

            ctk.CTkLabel(
                weekdays,
                text=name,
                font=("Arial", 14, "bold")
            ).grid(
                row=0,
                column=column,
                sticky="ew",
                pady=5
            )

        # CALENDAR GRID

        self.calendar_grid = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        self.calendar_grid.pack(
            fill="x",
            padx=12,
            pady=5
        )

        for column in range(7):

            self.calendar_grid.grid_columnconfigure(
                column,
                weight=1,
                uniform="days"
            )

        self.create_legend(panel)

    # ==========================================
    # CALENDAR LEGEND
    # ==========================================

    def create_legend(self, parent):

        legend = ctk.CTkFrame(
            parent,
            fg_color="transparent"
        )

        legend.pack(
            fill="x",
            padx=15,
            pady=12
        )

        items = [
            ("Appointment", "#2563EB"),
            ("Admission", "#D97706"),
            ("Discharge", "#16A34A"),
            ("Today", "#059669")
        ]

        for title, color in items:

            item = ctk.CTkFrame(
                legend,
                fg_color="transparent"
            )

            item.pack(
                side="left",
                padx=(0, 18)
            )

            ctk.CTkFrame(
                item,
                width=14,
                height=14,
                corner_radius=4,
                fg_color=color
            ).pack(
                side="left",
                padx=(0, 5)
            )

            ctk.CTkLabel(
                item,
                text=title,
                font=("Arial", 12)
            ).pack(
                side="left"
            )

    # ==========================================
    # DRAW MONTHLY CALENDAR
    # ==========================================

    def draw_calendar(self):

        for widget in self.calendar_grid.winfo_children():

            widget.destroy()

        self.month_label.configure(
            text=(
                f"{calendar.month_name[self.current_month]}"
                f" {self.current_year}"
            )
        )

        weeks = calendar.Calendar(
            firstweekday=calendar.MONDAY
        ).monthdayscalendar(
            self.current_year,
            self.current_month
        )

        today = date.today()

        for row, week in enumerate(weeks):

            for column, day in enumerate(week):

                if day == 0:

                    empty = ctk.CTkFrame(
                        self.calendar_grid,
                        height=85,
                        fg_color="transparent"
                    )

                    empty.grid(
                        row=row,
                        column=column,
                        sticky="nsew",
                        padx=3,
                        pady=3
                    )

                    continue

                day_date = date(
                    self.current_year,
                    self.current_month,
                    day
                )

                events = self.event_map.get(
                    day_date.isoformat(),
                    {}
                )

                appointment_count = events.get(
                    "appointments", 0
                )

                admission_count = events.get(
                    "admissions", 0
                )

                discharge_count = events.get(
                    "discharges", 0
                )

                selected = (
                    day_date == self.selected_date
                )

                is_today = (
                    day_date == today
                )

                background = (
                    ("#DBEAFE", "#1E3A5F")
                    if selected
                    else ("#F8FAFC", "#263244")
                )

                border_color = (
                    "#059669"
                    if is_today
                    else "#2563EB"
                )

                border_width = (
                    2
                    if selected or is_today
                    else 0
                )

                cell = ctk.CTkFrame(
                    self.calendar_grid,
                    height=85,
                    corner_radius=8,
                    fg_color=background,
                    border_width=border_width,
                    border_color=border_color
                )

                cell.grid(
                    row=row,
                    column=column,
                    sticky="nsew",
                    padx=3,
                    pady=3
                )

                cell.grid_propagate(False)

                cell.grid_columnconfigure(
                    0,
                    weight=1
                )

                day_label = ctk.CTkLabel(
                    cell,
                    text=str(day),
                    font=("Arial", 17, "bold"),
                    text_color=(
                        ("#047857", "#6EE7B7")
                        if is_today
                        else ("#0F172A", "#F8FAFC")
                    )
                )

                day_label.grid(
                    row=0,
                    column=0,
                    sticky="w",
                    padx=8,
                    pady=(4, 0)
                )

                indicators = ctk.CTkFrame(
                    cell,
                    fg_color="transparent"
                )

                indicators.grid(
                    row=1,
                    column=0,
                    sticky="ew",
                    padx=5,
                    pady=2
                )

                event_indicators = [
                    ("A", appointment_count, "#2563EB"),
                    ("IN", admission_count, "#D97706"),
                    ("OUT", discharge_count, "#16A34A")
                ]

                clickable_widgets = [
                    cell,
                    day_label,
                    indicators
                ]

                for label, count, color in event_indicators:

                    if count > 0:

                        badge = ctk.CTkLabel(
                            indicators,
                            text=f"{label}:{count}",
                            fg_color=color,
                            text_color="white",
                            corner_radius=4,
                            font=("Arial", 10, "bold")
                        )

                        badge.pack(
                            side="left",
                            padx=2
                        )

                        clickable_widgets.append(badge)

                for widget in clickable_widgets:

                    widget.bind(
                        "<Button-1>",
                        lambda event, selected_date=day_date:
                            self.select_date(selected_date)
                    )

    # ==========================================
    # PREVIOUS MONTH
    # ==========================================

    def previous_month(self):

        if (
            self.current_year == 1
            and self.current_month == 1
        ):

            return

        if self.current_month == 1:

            self.current_month = 12
            self.current_year -= 1

        else:

            self.current_month -= 1

        self.selected_date = date(
            self.current_year,
            self.current_month,
            1
        )

        self.refresh_calendar()

    # ==========================================
    # NEXT MONTH
    # ==========================================

    def next_month(self):

        if (
            self.current_year == 9999
            and self.current_month == 12
        ):

            return

        if self.current_month == 12:

            self.current_month = 1
            self.current_year += 1

        else:

            self.current_month += 1

        self.selected_date = date(
            self.current_year,
            self.current_month,
            1
        )

        self.refresh_calendar()

    # ==========================================
    # GO TO TODAY
    # ==========================================

    def go_to_today(self):

        today = date.today()

        self.current_year = today.year
        self.current_month = today.month
        self.selected_date = today

        self.refresh_calendar()

    # ==========================================
    # SELECT DATE
    # ==========================================

    def select_date(self, selected_date):

        self.selected_date = selected_date

        self.draw_calendar()
        self.load_daily_events()

    # ==========================================
    # SELECTED DATE EVENT PANEL
    # ==========================================

    def create_event_panel(self):

        panel = ctk.CTkFrame(
            self.content,
            corner_radius=12
        )

        panel.pack(
            fill="both",
            expand=True,
            padx=5,
            pady=(15, 10)
        )

        header = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        header.pack(
            fill="x",
            padx=15,
            pady=15
        )

        self.selected_date_label = ctk.CTkLabel(
            header,
            text="Selected Date Events",
            font=("Arial", 20, "bold")
        )

        self.selected_date_label.pack(
            side="left"
        )

        self.event_filter = ctk.CTkOptionMenu(
            header,
            values=[
                "All",
                "Appointments",
                "Admissions",
                "Discharges"
            ],
            width=150,
            command=lambda value:
                self.load_daily_events()
        )

        self.event_filter.pack(
            side="right"
        )

        self.event_count = ctk.CTkLabel(
            panel,
            text="Matching Events: 0",
            font=("Arial", 14, "bold")
        )

        self.event_count.pack(
            anchor="w",
            padx=15,
            pady=5
        )

        table_frame = ctk.CTkFrame(panel)

        table_frame.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=8
        )

        columns = (
            "id",
            "type",
            "time",
            "patient",
            "doctor",
            "bed",
            "status"
        )

        self.event_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=7,
            selectmode="browse"
        )

        headings = {
            "id": "Event ID",
            "type": "Event Type",
            "time": "Time",
            "patient": "Patient",
            "doctor": "Doctor",
            "bed": "Bed",
            "status": "Status"
        }

        widths = {
            "id": 95,
            "type": 100,
            "time": 80,
            "patient": 160,
            "doctor": 160,
            "bed": 80,
            "status": 100
        }

        for column in columns:

            self.event_table.heading(
                column,
                text=headings[column]
            )

            self.event_table.column(
                column,
                width=widths[column],
                minwidth=60,
                anchor="center"
            )

        vertical = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.event_table.yview
        )

        horizontal = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.event_table.xview
        )

        self.event_table.configure(
            yscrollcommand=vertical.set,
            xscrollcommand=horizontal.set
        )

        self.event_table.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        vertical.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        horizontal.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        table_frame.grid_columnconfigure(
            0,
            weight=1
        )

        table_frame.grid_rowconfigure(
            0,
            weight=1
        )

        self.event_table.tag_configure(
            "Appointment",
            foreground="#2563EB"
        )

        self.event_table.tag_configure(
            "Admission",
            foreground="#D97706"
        )

        self.event_table.tag_configure(
            "Discharge",
            foreground="#15803D"
        )

        self.event_table.tag_configure(
            "Cancelled",
            foreground="#DC2626"
        )

        self.event_table.bind(
            "<Double-1>",
            lambda event: self.view_event()
        )

        ctk.CTkButton(
            panel,
            text="View Event Details",
            command=self.view_event
        ).pack(
            anchor="w",
            padx=15,
            pady=12
        )

    # ==========================================
    # LOAD DAILY EVENTS
    # ==========================================

    def load_daily_events(self):

        self.selected_date_label.configure(
            text=(
                "Events - "
                + self.selected_date.strftime(
                    "%d %B %Y"
                )
            )
        )

        for item in self.event_table.get_children():

            self.event_table.delete(item)

        self.daily_event_records = {}

        events = get_daily_events(
            self.selected_date.isoformat(),
            self.event_filter.get()
        )

        for index, event in enumerate(events):

            item_id = str(index)

            self.daily_event_records[item_id] = event

            tag = (
                "Cancelled"
                if event["status"] == "Cancelled"
                else event["event_type"]
            )

            self.event_table.insert(
                "",
                "end",
                iid=item_id,
                values=(
                    event["event_id"],
                    event["event_type"],
                    event["event_time"],
                    event["patient_name"],
                    event["doctor_name"],
                    event["bed_number"],
                    event["status"]
                ),
                tags=(tag,)
            )

        self.event_count.configure(
            text=f"Matching Events: {len(events)}"
        )

    # ==========================================
    # VIEW EVENT DETAILS
    # ==========================================

    def view_event(self):

        selected = self.event_table.selection()

        if not selected:

            messagebox.showwarning(
                "Select Event",
                "Please select an event first."
            )

            return

        event = self.daily_event_records.get(
            selected[0]
        )

        if not event:

            return

        window = ctk.CTkToplevel(self)

        window.title("Calendar Event Details")

        window.geometry("580x500")

        window.transient(
            self.winfo_toplevel()
        )

        window.grab_set()

        ctk.CTkLabel(
            window,
            text="Hospital Event Details",
            font=("Arial", 24, "bold")
        ).pack(
            pady=15
        )

        textbox = ctk.CTkTextbox(
            window,
            font=("Arial", 15),
            wrap="word"
        )

        textbox.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=10
        )

        details = (
            f"Event ID: {event['event_id']}\n\n"
            f"Event Type: {event['event_type']}\n\n"
            f"Date: {event['event_date']}\n\n"
            f"Time: {event['event_time']}\n\n"
            f"Patient: {event['patient_name']}\n\n"
            f"Doctor: {event['doctor_name']}\n\n"
            f"Bed Number: {event['bed_number']}\n\n"
            f"Status: {event['status']}\n\n"
            f"Description:\n"
            f"{event['description'] or 'Not provided'}"
        )

        textbox.insert(
            "1.0",
            details
        )

        textbox.configure(
            state="disabled"
        )

        ctk.CTkButton(
            window,
            text="Close",
            command=window.destroy
        ).pack(
            pady=15
        )

    # ==========================================
    # REFRESH STATISTICS
    # ==========================================

    def refresh_statistics(self):

        stats = get_calendar_statistics(
            self.current_year,
            self.current_month
        )

        mapping = {
            "Total Events": "total_events",
            "Appointments": "appointments",
            "Admissions": "admissions",
            "Discharges": "discharges"
        }

        for title, key in mapping.items():

            self.stat_labels[title].configure(
                text=str(stats[key])
            )

    # ==========================================
    # REFRESH CALENDAR
    # ==========================================

    def refresh_calendar(self):

        self.event_map = get_monthly_event_map(
            self.current_year,
            self.current_month
        )

        self.refresh_statistics()
        self.draw_calendar()
        self.load_daily_events()