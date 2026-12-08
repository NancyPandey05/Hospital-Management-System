import customtkinter as ctk
import tkinter as tk

from tkinter import ttk, messagebox
from datetime import date

from services.appointment_service import (
    add_appointment,
    get_all_appointments,
    get_appointment,
    update_appointment,
    cancel_appointment,
    complete_appointment,
    get_patient_options,
    get_doctor_options
)


# ==========================================
# APPOINTMENT MANAGEMENT
# ==========================================

class AppointmentManagementFrame(ctk.CTkScrollableFrame):

    def __init__(self, parent):

        super().__init__(
            parent,
            fg_color="transparent"
        )

        self.selected_appointment_id = None

        self.patient_options = {}
        self.doctor_options = {}

        self.grid_columnconfigure(0, weight=1)

        self.create_header()
        self.create_form()
        self.create_filters()
        self.create_table()

        self.load_options()
        self.refresh_table()

    # ==========================================
    # HEADER
    # ==========================================

    def create_header(self):

        ctk.CTkLabel(
            self,
            text="Appointment Management",
            font=("Arial", 26, "bold")
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=10,
            pady=(10, 5)
        )

        ctk.CTkLabel(
            self,
            text="Book, reschedule and manage patient appointments.",
            font=("Arial", 14)
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=10,
            pady=(0, 20)
        )

    # ==========================================
    # APPOINTMENT FORM
    # ==========================================

    def create_form(self):

        self.form_frame = ctk.CTkFrame(
            self,
            corner_radius=15
        )

        self.form_frame.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=10,
            pady=10
        )

        for column in range(2):

            self.form_frame.grid_columnconfigure(
                column,
                weight=1
            )

        self.form_title = ctk.CTkLabel(
            self.form_frame,
            text="Book New Appointment",
            font=("Arial", 21, "bold")
        )

        self.form_title.grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="w",
            padx=20,
            pady=20
        )

        # PATIENT SELECTION

        ctk.CTkLabel(
            self.form_frame,
            text="Select Patient *",
            font=("Arial", 13, "bold")
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=15
        )

        self.patient_menu = ctk.CTkOptionMenu(
            self.form_frame,
            values=["Select Patient"],
            height=38
        )

        self.patient_menu.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=15,
            pady=(5, 15)
        )

        # DOCTOR SELECTION

        ctk.CTkLabel(
            self.form_frame,
            text="Select Doctor *",
            font=("Arial", 13, "bold")
        ).grid(
            row=1,
            column=1,
            sticky="w",
            padx=15
        )

        self.doctor_menu = ctk.CTkOptionMenu(
            self.form_frame,
            values=["Select Doctor"],
            height=38
        )

        self.doctor_menu.grid(
            row=2,
            column=1,
            sticky="ew",
            padx=15,
            pady=(5, 15)
        )

        # APPOINTMENT DATE

        ctk.CTkLabel(
            self.form_frame,
            text="Appointment Date *",
            font=("Arial", 13, "bold")
        ).grid(
            row=3,
            column=0,
            sticky="w",
            padx=15
        )

        self.date_entry = ctk.CTkEntry(
            self.form_frame,
            placeholder_text="YYYY-MM-DD",
            height=38
        )

        self.date_entry.grid(
            row=4,
            column=0,
            sticky="ew",
            padx=15,
            pady=(5, 15)
        )

        self.date_entry.insert(
            0,
            date.today().isoformat()
        )

        # APPOINTMENT TIME

        ctk.CTkLabel(
            self.form_frame,
            text="Appointment Time * (24-hour)",
            font=("Arial", 13, "bold")
        ).grid(
            row=3,
            column=1,
            sticky="w",
            padx=15
        )

        self.time_entry = ctk.CTkEntry(
            self.form_frame,
            placeholder_text="HH:MM",
            height=38
        )

        self.time_entry.grid(
            row=4,
            column=1,
            sticky="ew",
            padx=15,
            pady=(5, 15)
        )

        # CONSULTATION REASON

        ctk.CTkLabel(
            self.form_frame,
            text="Reason for Appointment *",
            font=("Arial", 13, "bold")
        ).grid(
            row=5,
            column=0,
            columnspan=2,
            sticky="w",
            padx=15
        )

        self.reason_entry = ctk.CTkEntry(
            self.form_frame,
            placeholder_text="Enter consultation reason",
            height=38
        )

        self.reason_entry.grid(
            row=6,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=15,
            pady=(5, 15)
        )

        # FORM BUTTONS

        buttons = ctk.CTkFrame(
            self.form_frame,
            fg_color="transparent"
        )

        buttons.grid(
            row=7,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=15,
            pady=20
        )

        self.save_button = ctk.CTkButton(
            buttons,
            text="Book Appointment",
            height=40,
            fg_color="#2563EB",
            command=self.save_appointment
        )

        self.save_button.pack(
            side="left",
            padx=5
        )

        ctk.CTkButton(
            buttons,
            text="Clear Form",
            height=40,
            fg_color="#64748B",
            command=self.clear_form
        ).pack(
            side="left",
            padx=5
        )

        ctk.CTkButton(
            buttons,
            text="Refresh Options",
            height=40,
            command=self.load_options
        ).pack(
            side="left",
            padx=5
        )

    # ==========================================
    # LOAD PATIENTS AND DOCTORS
    # ==========================================

    def load_options(self):

        current_patient = self.patient_menu.get()
        current_doctor = self.doctor_menu.get()

        self.patient_options = {}
        self.doctor_options = {}

        for patient in get_patient_options():

            label = (
                f'PAT-{patient["patient_id"]:04d}'
                f' | {patient["full_name"]}'
            )

            self.patient_options[label] = (
                patient["patient_id"]
            )

        for doctor in get_doctor_options():

            label = (
                f'DOC-{doctor["doctor_id"]:04d}'
                f' | {doctor["full_name"]}'
                f' | {doctor["specialization"]}'
            )

            self.doctor_options[label] = (
                doctor["doctor_id"]
            )

        self.patient_menu.configure(
            values=["Select Patient"]
            + list(self.patient_options.keys())
        )

        self.doctor_menu.configure(
            values=["Select Doctor"]
            + list(self.doctor_options.keys())
        )

        self.patient_menu.set(
            current_patient
            if current_patient in self.patient_options
            else "Select Patient"
        )

        self.doctor_menu.set(
            current_doctor
            if current_doctor in self.doctor_options
            else "Select Doctor"
        )

    # ==========================================
    # SEARCH AND FILTERS
    # ==========================================

    def create_filters(self):

        frame = ctk.CTkFrame(
            self,
            corner_radius=12
        )

        frame.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=10,
            pady=10
        )

        frame.grid_columnconfigure(
            0,
            weight=1
        )

        ctk.CTkLabel(
            frame,
            text="Search Appointments",
            font=("Arial", 13, "bold")
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=15,
            pady=(12, 0)
        )

        self.search_var = tk.StringVar()

        ctk.CTkEntry(
            frame,
            textvariable=self.search_var,
            height=38
        ).grid(
            row=1,
            column=0,
            sticky="ew",
            padx=15,
            pady=(5, 15)
        )

        ctk.CTkLabel(
            frame,
            text="Appointment Status"
        ).grid(
            row=0,
            column=1,
            pady=(12, 0)
        )

        self.status_filter = ctk.CTkOptionMenu(
            frame,
            values=[
                "All",
                "Scheduled",
                "Completed",
                "Cancelled"
            ],
            command=lambda _: self.refresh_table()
        )

        self.status_filter.grid(
            row=1,
            column=1,
            padx=10,
            pady=(5, 15)
        )

        self.status_filter.set("All")

        ctk.CTkLabel(
            frame,
            text="Filter by Date"
        ).grid(
            row=0,
            column=2,
            pady=(12, 0)
        )

        self.date_filter = ctk.CTkEntry(
            frame,
            placeholder_text="YYYY-MM-DD",
            width=140,
            height=38
        )

        self.date_filter.grid(
            row=1,
            column=2,
            padx=10,
            pady=(5, 15)
        )

        ctk.CTkButton(
            frame,
            text="Apply",
            width=80,
            command=self.refresh_table
        ).grid(
            row=1,
            column=3,
            padx=5,
            pady=(5, 15)
        )

        ctk.CTkButton(
            frame,
            text="Reset Filters",
            width=110,
            command=self.reset_filters
        ).grid(
            row=1,
            column=4,
            padx=15,
            pady=(5, 15)
        )

        self.search_var.trace_add(
            "write",
            lambda *_: self.refresh_table()
        )

    # ==========================================
    # APPOINTMENT TABLE
    # ==========================================

    def create_table(self):

        frame = ctk.CTkFrame(
            self,
            corner_radius=15
        )

        frame.grid(
            row=4,
            column=0,
            sticky="ew",
            padx=10,
            pady=10
        )

        frame.grid_columnconfigure(
            0,
            weight=1
        )

        self.record_count = ctk.CTkLabel(
            frame,
            text="Matching Appointments: 0",
            font=("Arial", 18, "bold")
        )

        self.record_count.grid(
            row=0,
            column=0,
            sticky="w",
            padx=20,
            pady=15
        )

        columns = (
            "id",
            "patient",
            "doctor",
            "date",
            "time",
            "reason",
            "status"
        )

        style = ttk.Style(self)

        style.configure(
            "Appointments.Treeview",
            rowheight=32,
            font=("Arial", 11)
        )

        style.configure(
            "Appointments.Treeview.Heading",
            font=("Arial", 11, "bold")
        )

        self.appointment_table = ttk.Treeview(
            frame,
            columns=columns,
            show="headings",
            height=7,
            selectmode="browse",
            style="Appointments.Treeview"
        )

        headings = {
            "id": ("Appointment ID", 120),
            "patient": ("Patient", 170),
            "doctor": ("Doctor", 170),
            "date": ("Date", 100),
            "time": ("Time", 80),
            "reason": ("Reason", 180),
            "status": ("Status", 100)
        }

        for column, (title, width) in headings.items():

            self.appointment_table.heading(
                column,
                text=title
            )

            self.appointment_table.column(
                column,
                width=width,
                minwidth=50,
                anchor="center"
            )

        self.appointment_table.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=(15, 0)
        )

        vertical = ttk.Scrollbar(
            frame,
            orient="vertical",
            command=self.appointment_table.yview
        )

        vertical.grid(
            row=1,
            column=1,
            sticky="ns",
            padx=(0, 15)
        )

        horizontal = ttk.Scrollbar(
            frame,
            orient="horizontal",
            command=self.appointment_table.xview
        )

        horizontal.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=(15, 0)
        )

        self.appointment_table.configure(
            yscrollcommand=vertical.set,
            xscrollcommand=horizontal.set
        )

        self.appointment_table.tag_configure(
            "Scheduled",
            foreground="#2563EB"
        )

        self.appointment_table.tag_configure(
            "Completed",
            foreground="#15803D"
        )

        self.appointment_table.tag_configure(
            "Cancelled",
            foreground="#DC2626"
        )

        actions = ctk.CTkFrame(
            frame,
            fg_color="transparent"
        )

        actions.grid(
            row=3,
            column=0,
            sticky="w",
            padx=15,
            pady=15
        )

        ctk.CTkButton(
            actions,
            text="Reschedule",
            fg_color="#D97706",
            command=self.edit_selected
        ).pack(
            side="left",
            padx=5
        )

        ctk.CTkButton(
            actions,
            text="Cancel Appointment",
            fg_color="#DC2626",
            command=self.cancel_selected
        ).pack(
            side="left",
            padx=5
        )

        ctk.CTkButton(
            actions,
            text="Mark Completed",
            fg_color="#16A34A",
            command=self.complete_selected
        ).pack(
            side="left",
            padx=5
        )

        ctk.CTkButton(
            actions,
            text="Refresh",
            command=self.refresh_table
        ).pack(
            side="left",
            padx=5
        )

    # ==========================================
    # SAVE APPOINTMENT
    # ==========================================

    def save_appointment(self):

        try:

            data = {
                "patient_id": self.patient_options.get(
                    self.patient_menu.get()
                ),

                "doctor_id": self.doctor_options.get(
                    self.doctor_menu.get()
                ),

                "appointment_date": self.date_entry.get(),

                "appointment_time": self.time_entry.get(),

                "reason": self.reason_entry.get()
            }

            if self.selected_appointment_id is None:

                appointment_id = add_appointment(data)

                messagebox.showinfo(
                    "Success",
                    "Appointment booked successfully.\n"
                    f"Appointment ID: APT-{appointment_id:04d}",
                    parent=self.winfo_toplevel()
                )

            else:

                update_appointment(
                    self.selected_appointment_id,
                    data
                )

                messagebox.showinfo(
                    "Success",
                    "Appointment rescheduled successfully.",
                    parent=self.winfo_toplevel()
                )

            self.clear_form()
            self.reset_filters()

        except Exception as error:

            messagebox.showerror(
                "Appointment Error",
                str(error),
                parent=self.winfo_toplevel()
            )

    # ==========================================
    # REFRESH TABLE
    # ==========================================

    def refresh_table(self):

        if not hasattr(self, "appointment_table"):
            return

        try:

            filter_date = self.date_filter.get().strip()

            if filter_date:

                try:

                    parsed_date = date.fromisoformat(
                        filter_date
                    )

                    if parsed_date.isoformat() != filter_date:
                        raise ValueError

                except ValueError:

                    raise ValueError(
                        "Filter date must be in YYYY-MM-DD format."
                    )

            appointments = get_all_appointments(
                search=self.search_var.get(),
                status=self.status_filter.get(),
                appointment_date=filter_date
            )

            for item in self.appointment_table.get_children():

                self.appointment_table.delete(item)

            for appointment in appointments:

                appointment_id = appointment[
                    "appointment_id"
                ]

                self.appointment_table.insert(
                    "",
                    "end",
                    iid=str(appointment_id),
                    values=(
                        f"APT-{appointment_id:04d}",
                        appointment["patient_name"],
                        appointment["doctor_name"],
                        appointment["appointment_date"],
                        appointment["appointment_time"],
                        appointment["reason"],
                        appointment["status"]
                    ),
                    tags=(appointment["status"],)
                )

            self.record_count.configure(
                text=(
                    f"Matching Appointments: "
                    f"{len(appointments)}"
                )
            )

        except Exception as error:

            messagebox.showerror(
                "Error",
                str(error),
                parent=self.winfo_toplevel()
            )

    # ==========================================
    # SELECT APPOINTMENT
    # ==========================================

    def get_selected_id(self):

        selected = self.appointment_table.selection()

        if not selected:

            messagebox.showwarning(
                "Selection Required",
                "Please select an appointment.",
                parent=self.winfo_toplevel()
            )

            return None

        return int(selected[0])

    # ==========================================
    # RESCHEDULE APPOINTMENT
    # ==========================================

    def edit_selected(self):

        appointment_id = self.get_selected_id()

        if appointment_id is None:
            return

        try:

            appointment = get_appointment(
                appointment_id
            )

            if appointment is None:

                raise ValueError(
                    "Appointment not found."
                )

            if appointment["status"] != "Scheduled":

                raise ValueError(
                    "Only scheduled appointments can "
                    "be rescheduled."
                )

            self.load_options()

            patient_label = next(
                (
                    label
                    for label, value
                    in self.patient_options.items()
                    if value == appointment["patient_id"]
                ),
                "Select Patient"
            )

            doctor_label = next(
                (
                    label
                    for label, value
                    in self.doctor_options.items()
                    if value == appointment["doctor_id"]
                ),
                "Select Doctor"
            )

            self.selected_appointment_id = appointment_id

            self.patient_menu.set(patient_label)
            self.doctor_menu.set(doctor_label)

            self.date_entry.delete(0, "end")
            self.date_entry.insert(
                0,
                appointment["appointment_date"]
            )

            self.time_entry.delete(0, "end")
            self.time_entry.insert(
                0,
                appointment["appointment_time"]
            )

            self.reason_entry.delete(0, "end")
            self.reason_entry.insert(
                0,
                appointment["reason"] or ""
            )

            self.form_title.configure(
                text=f"Reschedule APT-{appointment_id:04d}"
            )

            self.save_button.configure(
                text="Update Appointment"
            )

            self.date_entry.focus_set()

        except Exception as error:

            messagebox.showerror(
                "Error",
                str(error),
                parent=self.winfo_toplevel()
            )

    # ==========================================
    # CANCEL APPOINTMENT
    # ==========================================

    def cancel_selected(self):

        appointment_id = self.get_selected_id()

        if appointment_id is None:
            return

        confirmed = messagebox.askyesno(
            "Confirm Cancellation",
            f"Cancel appointment APT-{appointment_id:04d}?",
            parent=self.winfo_toplevel()
        )

        if not confirmed:
            return

        try:

            cancel_appointment(appointment_id)

            if self.selected_appointment_id == appointment_id:
                self.clear_form()

            self.refresh_table()

            messagebox.showinfo(
                "Success",
                "Appointment cancelled successfully.",
                parent=self.winfo_toplevel()
            )

        except Exception as error:

            messagebox.showerror(
                "Error",
                str(error),
                parent=self.winfo_toplevel()
            )

    # ==========================================
    # COMPLETE APPOINTMENT
    # ==========================================

    def complete_selected(self):

        appointment_id = self.get_selected_id()

        if appointment_id is None:
            return

        confirmed = messagebox.askyesno(
            "Confirm Completion",
            f"Complete appointment APT-{appointment_id:04d}?",
            parent=self.winfo_toplevel()
        )

        if not confirmed:
            return

        try:

            complete_appointment(appointment_id)

            if self.selected_appointment_id == appointment_id:
                self.clear_form()

            self.refresh_table()

            messagebox.showinfo(
                "Success",
                "Appointment marked as completed.",
                parent=self.winfo_toplevel()
            )

        except Exception as error:

            messagebox.showerror(
                "Error",
                str(error),
                parent=self.winfo_toplevel()
            )

    # ==========================================
    # CLEAR FORM
    # ==========================================

    def clear_form(self):

        self.selected_appointment_id = None

        self.patient_menu.set("Select Patient")
        self.doctor_menu.set("Select Doctor")

        self.date_entry.delete(0, "end")
        self.date_entry.insert(
            0,
            date.today().isoformat()
        )

        self.time_entry.delete(0, "end")
        self.reason_entry.delete(0, "end")

        self.form_title.configure(
            text="Book New Appointment"
        )

        self.save_button.configure(
            text="Book Appointment"
        )

    # ==========================================
    # RESET FILTERS
    # ==========================================

    def reset_filters(self):

        self.status_filter.set("All")
        self.date_filter.delete(0, "end")
        self.search_var.set("")

        self.refresh_table()