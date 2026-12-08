import customtkinter as ctk
import tkinter as tk

from tkinter import ttk, messagebox

from services.doctor_service import (
    add_doctor,
    get_all_doctors,
    get_doctor,
    update_doctor,
    delete_doctor,
    validate_doctor,
    check_duplicate_doctor,
    get_specializations
)


# ==========================================
# MEDICAL SPECIALIZATIONS
# ==========================================

SPECIALIZATIONS = [
    "General Medicine",
    "Cardiology",
    "Neurology",
    "Orthopedics",
    "Dermatology",
    "Pediatrics",
    "Gynecology",
    "ENT",
    "Ophthalmology",
    "Dentistry",
    "Psychiatry",
    "Radiology",
    "General Surgery",
    "Urology",
    "Emergency Medicine",
    "Other"
]


# ==========================================
# DOCTOR MANAGEMENT FRAME
# ==========================================

class DoctorManagementFrame(ctk.CTkScrollableFrame):

    def __init__(self, parent):

        super().__init__(
            parent,
            fg_color="transparent"
        )

        self.selected_doctor_id = None
        self.entries = {}

        self.grid_columnconfigure(0, weight=1)

        self.create_header()
        self.create_form()
        self.create_filters()
        self.create_table()

        self.refresh_table()

    # ==========================================
    # HEADER
    # ==========================================

    def create_header(self):

        ctk.CTkLabel(
            self,
            text="Doctor Management",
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
            text="Register and manage doctors, specialties and availability.",
            font=("Arial", 14)
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=10,
            pady=(0, 20)
        )

    # ==========================================
    # DOCTOR REGISTRATION FORM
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

        for column in range(4):

            self.form_frame.grid_columnconfigure(
                column,
                weight=1
            )

        self.form_title = ctk.CTkLabel(
            self.form_frame,
            text="Register New Doctor",
            font=("Arial", 21, "bold")
        )

        self.form_title.grid(
            row=0,
            column=0,
            columnspan=4,
            sticky="w",
            padx=20,
            pady=20
        )

        fields = [
            ("Doctor Name *", "full_name"),
            ("Specialization *", "specialization"),
            ("Qualification *", "qualification"),
            ("Phone Number *", "phone"),
            ("Email Address", "email"),
            ("Consultation Fee (INR) *", "consultation_fee"),
            ("Availability *", "status")
        ]

        for index, (label, key) in enumerate(fields):

            row = 1 + (index // 4) * 2
            column = index % 4

            ctk.CTkLabel(
                self.form_frame,
                text=label,
                font=("Arial", 13, "bold")
            ).grid(
                row=row,
                column=column,
                sticky="w",
                padx=15,
                pady=5
            )

            if key == "specialization":

                widget = ctk.CTkOptionMenu(
                    self.form_frame,
                    values=[
                        "Select Specialization"
                    ] + SPECIALIZATIONS
                )

                widget.set("Select Specialization")

            elif key == "status":

                widget = ctk.CTkOptionMenu(
                    self.form_frame,
                    values=[
                        "Available",
                        "Unavailable"
                    ]
                )

                widget.set("Available")

            else:

                widget = ctk.CTkEntry(
                    self.form_frame,
                    placeholder_text=label.replace(" *", ""),
                    height=38
                )

            widget.grid(
                row=row + 1,
                column=column,
                sticky="ew",
                padx=15,
                pady=(0, 15)
            )

            self.entries[key] = widget

        # ======================================
        # FORM BUTTONS
        # ======================================

        buttons = ctk.CTkFrame(
            self.form_frame,
            fg_color="transparent"
        )

        buttons.grid(
            row=5,
            column=0,
            columnspan=4,
            sticky="ew",
            padx=15,
            pady=(10, 20)
        )

        self.save_button = ctk.CTkButton(
            buttons,
            text="Register Doctor",
            height=40,
            fg_color="#2563EB",
            command=self.save_doctor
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
            hover_color="#475569",
            command=self.clear_form
        ).pack(
            side="left",
            padx=5
        )

        ctk.CTkLabel(
            buttons,
            text="* Required fields",
            text_color=("#475569", "#94A3B8")
        ).pack(
            side="right",
            padx=10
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
            text="Search Doctors",
            font=("Arial", 13, "bold")
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=15,
            pady=(12, 0)
        )

        self.search_var = tk.StringVar()

        self.search_entry = ctk.CTkEntry(
            frame,
            textvariable=self.search_var,
            height=38
        )

        self.search_entry.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=15,
            pady=(5, 15)
        )

        ctk.CTkLabel(
            frame,
            text="Specialization"
        ).grid(
            row=0,
            column=1,
            padx=8,
            pady=(12, 0)
        )

        specializations = sorted(
            set(SPECIALIZATIONS + get_specializations())
        )

        self.specialization_filter = ctk.CTkOptionMenu(
            frame,
            values=["All"] + specializations,
            width=180,
            command=lambda _: self.refresh_table()
        )

        self.specialization_filter.grid(
            row=1,
            column=1,
            padx=8,
            pady=(5, 15)
        )

        self.specialization_filter.set("All")

        ctk.CTkLabel(
            frame,
            text="Availability"
        ).grid(
            row=0,
            column=2,
            padx=8,
            pady=(12, 0)
        )

        self.status_filter = ctk.CTkOptionMenu(
            frame,
            values=[
                "All",
                "Available",
                "Unavailable"
            ],
            command=lambda _: self.refresh_table()
        )

        self.status_filter.grid(
            row=1,
            column=2,
            padx=8,
            pady=(5, 15)
        )

        self.status_filter.set("All")

        ctk.CTkButton(
            frame,
            text="Reset Filters",
            width=115,
            command=self.reset_filters
        ).grid(
            row=1,
            column=3,
            padx=15,
            pady=(5, 15)
        )

        self.search_var.trace_add(
            "write",
            lambda *_: self.refresh_table()
        )

    # ==========================================
    # DOCTOR TABLE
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
            text="Matching Doctors: 0",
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
            "name",
            "specialization",
            "qualification",
            "phone",
            "fee",
            "status"
        )

        style = ttk.Style(self)

        style.configure(
            "Doctors.Treeview",
            rowheight=32,
            font=("Arial", 11)
        )

        style.configure(
            "Doctors.Treeview.Heading",
            font=("Arial", 11, "bold")
        )

        self.doctor_table = ttk.Treeview(
            frame,
            columns=columns,
            show="headings",
            height=7,
            selectmode="browse",
            style="Doctors.Treeview"
        )

        headings = {
            "id": ("Doctor ID", 90),
            "name": ("Doctor Name", 170),
            "specialization": ("Specialization", 160),
            "qualification": ("Qualification", 120),
            "phone": ("Phone Number", 120),
            "fee": ("Fee (INR)", 100),
            "status": ("Availability", 110)
        }

        for column, (title, width) in headings.items():

            self.doctor_table.heading(
                column,
                text=title
            )

            self.doctor_table.column(
                column,
                width=width,
                minwidth=50,
                anchor="center"
            )

        self.doctor_table.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=(15, 0),
            pady=(0, 5)
        )

        scrollbar = ttk.Scrollbar(
            frame,
            orient="vertical",
            command=self.doctor_table.yview
        )

        scrollbar.grid(
            row=1,
            column=1,
            sticky="ns",
            padx=(0, 15)
        )

        horizontal = ttk.Scrollbar(
            frame,
            orient="horizontal",
            command=self.doctor_table.xview
        )

        horizontal.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=(15, 0)
        )

        self.doctor_table.configure(
            yscrollcommand=scrollbar.set,
            xscrollcommand=horizontal.set
        )

        self.doctor_table.tag_configure(
            "Available",
            foreground="#15803D"
        )

        self.doctor_table.tag_configure(
            "Unavailable",
            foreground="#DC2626"
        )

        self.doctor_table.bind(
            "<Double-1>",
            lambda _: self.edit_selected()
        )

        # ======================================
        # TABLE ACTIONS
        # ======================================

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
            text="Edit Selected",
            fg_color="#D97706",
            hover_color="#B45309",
            command=self.edit_selected
        ).pack(
            side="left",
            padx=5
        )

        ctk.CTkButton(
            actions,
            text="Delete Selected",
            fg_color="#DC2626",
            hover_color="#B91C1C",
            command=self.delete_selected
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
    # GET FORM DATA
    # ==========================================

    def get_form_data(self):

        return {
            key: widget.get()
            for key, widget in self.entries.items()
        }

    # ==========================================
    # REGISTER OR UPDATE DOCTOR
    # ==========================================

    def save_doctor(self):

        try:

            data = validate_doctor(
                self.get_form_data()
            )

            duplicate = check_duplicate_doctor(
                data["full_name"],
                data["phone"],
                self.selected_doctor_id
            )

            if duplicate:

                confirmed = messagebox.askyesno(
                    "Possible Duplicate",
                    "A doctor with the same name and phone "
                    "number already exists.\n\nContinue anyway?",
                    parent=self.winfo_toplevel()
                )

                if not confirmed:
                    return

            if self.selected_doctor_id is None:

                doctor_id = add_doctor(data)

                messagebox.showinfo(
                    "Success",
                    "Doctor registered successfully.\n"
                    f"Doctor ID: DOC-{doctor_id:04d}",
                    parent=self.winfo_toplevel()
                )

            else:

                update_doctor(
                    self.selected_doctor_id,
                    data
                )

                messagebox.showinfo(
                    "Success",
                    "Doctor details updated successfully.",
                    parent=self.winfo_toplevel()
                )

            self.clear_form()
            self.reset_filters()

        except Exception as error:

            messagebox.showerror(
                "Error",
                str(error),
                parent=self.winfo_toplevel()
            )

    # ==========================================
    # REFRESH TABLE
    # ==========================================

    def refresh_table(self):

        if not hasattr(self, "doctor_table"):
            return

        try:

            doctors = get_all_doctors(
                search=self.search_var.get(),
                specialization=self.specialization_filter.get(),
                status=self.status_filter.get()
            )

            for item in self.doctor_table.get_children():

                self.doctor_table.delete(item)

            for doctor in doctors:

                doctor_id = doctor["doctor_id"]

                self.doctor_table.insert(
                    "",
                    "end",
                    iid=str(doctor_id),
                    values=(
                        f"DOC-{doctor_id:04d}",
                        doctor["full_name"],
                        doctor["specialization"],
                        doctor["qualification"],
                        doctor["phone"],
                        f'{doctor["consultation_fee"]:,.2f}',
                        doctor["status"]
                    ),
                    tags=(doctor["status"],)
                )

            self.record_count.configure(
                text=f"Matching Doctors: {len(doctors)}"
            )

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                str(error),
                parent=self.winfo_toplevel()
            )

    # ==========================================
    # SELECT DOCTOR
    # ==========================================

    def get_selected_id(self):

        selected = self.doctor_table.selection()

        if not selected:

            messagebox.showwarning(
                "Selection Required",
                "Please select a doctor from the table.",
                parent=self.winfo_toplevel()
            )

            return None

        return int(selected[0])

    # ==========================================
    # EDIT DOCTOR
    # ==========================================

    def edit_selected(self):

        doctor_id = self.get_selected_id()

        if doctor_id is None:
            return

        try:

            doctor = get_doctor(doctor_id)

            if doctor is None:

                raise ValueError(
                    "Doctor record not found."
                )

            self.selected_doctor_id = doctor_id

            for key, widget in self.entries.items():

                value = doctor.get(key)

                if key in [
                    "specialization",
                    "status"
                ]:

                    widget.set(str(value))

                else:

                    widget.delete(0, "end")

                    widget.insert(
                        0,
                        "" if value is None else str(value)
                    )

            self.form_title.configure(
                text=f"Edit Doctor - DOC-{doctor_id:04d}"
            )

            self.save_button.configure(
                text="Update Doctor"
            )

            self.entries["full_name"].focus_set()

        except Exception as error:

            messagebox.showerror(
                "Error",
                str(error),
                parent=self.winfo_toplevel()
            )

    # ==========================================
    # DELETE DOCTOR
    # ==========================================

    def delete_selected(self):

        doctor_id = self.get_selected_id()

        if doctor_id is None:
            return

        confirmed = messagebox.askyesno(
            "Confirm Deletion",
            f"Delete doctor DOC-{doctor_id:04d}?\n\n"
            "This action cannot be undone.",
            parent=self.winfo_toplevel()
        )

        if not confirmed:
            return

        try:

            delete_doctor(doctor_id)

            if self.selected_doctor_id == doctor_id:

                self.clear_form()

            self.refresh_table()

            messagebox.showinfo(
                "Success",
                "Doctor deleted successfully.",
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

        self.selected_doctor_id = None

        for key, widget in self.entries.items():

            if key == "specialization":

                widget.set(
                    "Select Specialization"
                )

            elif key == "status":

                widget.set("Available")

            else:

                widget.delete(0, "end")

        self.form_title.configure(
            text="Register New Doctor"
        )

        self.save_button.configure(
            text="Register Doctor"
        )

    # ==========================================
    # RESET FILTERS
    # ==========================================

    def reset_filters(self):

        self.specialization_filter.set("All")
        self.status_filter.set("All")
        self.search_var.set("")

        self.refresh_table()