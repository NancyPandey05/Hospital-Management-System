import customtkinter as ctk
import tkinter as tk

from tkinter import ttk, messagebox
from datetime import date

from services.patient_service import (
    add_patient,
    get_all_patients,
    get_patient,
    update_patient,
    delete_patient,
    check_duplicate_patient,
    validate_patient
)


class PatientManagementFrame(ctk.CTkScrollableFrame):

    def __init__(self, parent):
        super().__init__(
            parent,
            fg_color="transparent"
        )

        self.selected_patient_id = None

        self.entries = {}

        self.grid_columnconfigure(0, weight=1)

        self.create_header()
        self.create_form()
        self.create_filters()
        self.create_patient_table()

        self.refresh_table()

    # ==========================================
    # HEADER
    # ==========================================

    def create_header(self):

        ctk.CTkLabel(
            self,
            text="Patient Management",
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
            text="Register, search and manage patient records.",
            font=("Arial", 14)
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=10,
            pady=(0, 20)
        )

    # ==========================================
    # PATIENT FORM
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
            text="Register New Patient",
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
            ("Full Name *", "full_name"),
            ("Date of Birth *", "date_of_birth"),
            ("Gender *", "gender"),
            ("Blood Group", "blood_group"),
            ("Phone Number *", "phone"),
            ("Email Address", "email"),
            ("Emergency Contact", "emergency_contact"),
            ("Address", "address")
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
                pady=(5, 5)
            )

            if key == "gender":

                widget = ctk.CTkOptionMenu(
                    self.form_frame,
                    values=[
                        "Select Gender",
                        "Male",
                        "Female",
                        "Other"
                    ]
                )

            elif key == "blood_group":

                widget = ctk.CTkOptionMenu(
                    self.form_frame,
                    values=[
                        "Unknown",
                        "A+", "A-",
                        "B+", "B-",
                        "AB+", "AB-",
                        "O+", "O-"
                    ]
                )

            else:

                placeholder = (
                    "YYYY-MM-DD"
                    if key == "date_of_birth"
                    else label.replace(" *", "")
                )

                widget = ctk.CTkEntry(
                    self.form_frame,
                    placeholder_text=placeholder,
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

        self.entries["gender"].set("Select Gender")
        self.entries["blood_group"].set("Unknown")

        button_frame = ctk.CTkFrame(
            self.form_frame,
            fg_color="transparent"
        )

        button_frame.grid(
            row=5,
            column=0,
            columnspan=4,
            sticky="ew",
            padx=15,
            pady=(10, 20)
        )

        self.save_button = ctk.CTkButton(
            button_frame,
            text="Register Patient",
            height=40,
            fg_color="#2563EB",
            command=self.save_patient
        )

        self.save_button.pack(
            side="left",
            padx=5
        )

        ctk.CTkButton(
            button_frame,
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
            button_frame,
            text="* Required fields",
            text_color="#64748B"
        ).pack(
            side="right",
            padx=10
        )

    # ==========================================
    # SEARCH AND FILTERS
    # ==========================================

    def create_filters(self):

        filter_frame = ctk.CTkFrame(
            self,
            corner_radius=12
        )

        filter_frame.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=10,
            pady=10
        )

        filter_frame.grid_columnconfigure(
            0,
            weight=1
        )

        self.search_var = tk.StringVar()

        self.search_entry = ctk.CTkEntry(
            filter_frame,
            textvariable=self.search_var,
            placeholder_text="Search patient...",
            height=38
        )

        self.search_entry.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=15,
            pady=15
        )

        self.gender_filter = ctk.CTkOptionMenu(
            filter_frame,
            values=[
                "All",
                "Male",
                "Female",
                "Other"
            ],
            command=lambda _: self.refresh_table()
        )

        self.gender_filter.grid(
            row=0,
            column=1,
            padx=8
        )

        self.gender_filter.set("All")

        self.blood_filter = ctk.CTkOptionMenu(
            filter_frame,
            values=[
                "All",
                "Unknown",
                "A+", "A-",
                "B+", "B-",
                "AB+", "AB-",
                "O+", "O-"
            ],
            command=lambda _: self.refresh_table()
        )

        self.blood_filter.grid(
            row=0,
            column=2,
            padx=8
        )

        self.blood_filter.set("All")

        ctk.CTkButton(
            filter_frame,
            text="Reset Filters",
            width=110,
            command=self.reset_filters
        ).grid(
            row=0,
            column=3,
            padx=15
        )

        self.search_var.trace_add(
            "write",
            lambda *_: self.refresh_table()
        )

    # ==========================================
    # PATIENT TABLE
    # ==========================================

    def create_patient_table(self):

        table_frame = ctk.CTkFrame(
            self,
            corner_radius=15
        )

        table_frame.grid(
            row=4,
            column=0,
            sticky="ew",
            padx=10,
            pady=10
        )

        table_frame.grid_columnconfigure(
            0,
            weight=1
        )

        self.record_count = ctk.CTkLabel(
            table_frame,
            text="Registered Patients: 0",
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
            "age",
            "gender",
            "blood",
            "phone",
            "email"
        )

        style = ttk.Style(self)

        style.configure(
            "Patients.Treeview",
            rowheight=35,
            font=("Arial", 11)
        )

        style.configure(
            "Patients.Treeview.Heading",
            font=("Arial", 11, "bold")
        )

        self.patient_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=9,
            selectmode="browse",
            style="Patients.Treeview"
        )

        headings = {
            "id": ("Patient ID", 90),
            "name": ("Full Name", 180),
            "age": ("Age", 65),
            "gender": ("Gender", 90),
            "blood": ("Blood Group", 100),
            "phone": ("Phone Number", 130),
            "email": ("Email Address", 200)
        }

        for column, (title, width) in headings.items():

            self.patient_table.heading(
                column,
                text=title
            )

            self.patient_table.column(
                column,
                width=width,
                minwidth=50,
                anchor="center"
            )

        self.patient_table.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=(15, 0),
            pady=(0, 5)
        )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.patient_table.yview
        )

        scrollbar.grid(
            row=1,
            column=1,
            sticky="ns",
            padx=(0, 15)
        )

        self.patient_table.configure(
            yscrollcommand=scrollbar.set
        )

        horizontal = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.patient_table.xview
        )

        horizontal.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=(15, 0)
        )

        self.patient_table.configure(
            xscrollcommand=horizontal.set
        )

        self.patient_table.bind(
            "<Double-1>",
            lambda _: self.edit_selected()
        )

        actions = ctk.CTkFrame(
            table_frame,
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
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            actions,
            text="Delete Selected",
            fg_color="#DC2626",
            hover_color="#B91C1C",
            command=self.delete_selected
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            actions,
            text="Refresh",
            command=self.refresh_table
        ).pack(side="left", padx=5)

    # ==========================================
    # CALCULATE AGE
    # ==========================================

    @staticmethod
    def calculate_age(dob):

        try:

            birth = date.fromisoformat(dob)
            today = date.today()

            age = today.year - birth.year

            age -= (
                (today.month, today.day)
                <
                (birth.month, birth.day)
            )

            return age

        except (ValueError, TypeError):

            return "-"

    # ==========================================
    # COLLECT FORM DATA
    # ==========================================

    def get_form_data(self):

        return {
            key: widget.get()
            for key, widget in self.entries.items()
        }

    # ==========================================
    # SAVE PATIENT
    # ==========================================

    def save_patient(self):

        try:

            data = validate_patient(
                self.get_form_data()
            )

            duplicate = check_duplicate_patient(
                data["full_name"],
                data["phone"],
                self.selected_patient_id
            )

            if duplicate:

                confirmed = messagebox.askyesno(
                    "Possible Duplicate",
                    "A patient with the same name and phone "
                    "number already exists.\n\nContinue anyway?",
                    parent=self.winfo_toplevel()
                )

                if not confirmed:
                    return

            if self.selected_patient_id is None:

                patient_id = add_patient(data)

                messagebox.showinfo(
                    "Success",
                    f"Patient registered successfully.\n"
                    f"Patient ID: PAT-{patient_id:04d}",
                    parent=self.winfo_toplevel()
                )

            else:

                update_patient(
                    self.selected_patient_id,
                    data
                )

                messagebox.showinfo(
                    "Success",
                    "Patient details updated successfully.",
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

        if not hasattr(self, "patient_table"):
            return

        try:

            for item in self.patient_table.get_children():

                self.patient_table.delete(item)

            patients = get_all_patients(
                search=self.search_var.get(),
                gender=self.gender_filter.get(),
                blood_group=self.blood_filter.get()
            )

            for patient in patients:

                patient_id = patient["patient_id"]

                self.patient_table.insert(
                    "",
                    "end",
                    iid=str(patient_id),
                    values=(
                        f"PAT-{patient_id:04d}",
                        patient["full_name"],
                        self.calculate_age(
                            patient["date_of_birth"]
                        ),
                        patient["gender"],
                        patient["blood_group"] or "Unknown",
                        patient["phone"],
                        patient["email"] or "-"
                    )
                )

            self.record_count.configure(
                text=f"Matching Patients: {len(patients)}"
            )

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                str(error),
                parent=self.winfo_toplevel()
            )

    # ==========================================
    # GET SELECTED PATIENT
    # ==========================================

    def get_selected_id(self):

        selected = self.patient_table.selection()

        if not selected:

            messagebox.showwarning(
                "Selection Required",
                "Please select a patient from the table.",
                parent=self.winfo_toplevel()
            )

            return None

        return int(selected[0])

    # ==========================================
    # EDIT PATIENT
    # ==========================================

    def edit_selected(self):

        patient_id = self.get_selected_id()

        if patient_id is None:
            return

        try:

            patient = get_patient(patient_id)

            if patient is None:

                messagebox.showerror(
                    "Error",
                    "Patient record not found.",
                    parent=self.winfo_toplevel()
                )

                self.refresh_table()
                return

            self.selected_patient_id = patient_id

            for key, widget in self.entries.items():

                value = patient.get(key) or ""

                if key in ["gender", "blood_group"]:

                    widget.set(
                        value or "Unknown"
                    )

                else:

                    widget.delete(0, "end")
                    widget.insert(0, value)

            self.form_title.configure(
                text=f"Edit Patient - PAT-{patient_id:04d}"
            )

            self.save_button.configure(
                text="Update Patient"
            )

            self.entries["full_name"].focus_set()

        except Exception as error:

            messagebox.showerror(
                "Error",
                str(error),
                parent=self.winfo_toplevel()
            )

    # ==========================================
    # DELETE PATIENT
    # ==========================================

    def delete_selected(self):

        patient_id = self.get_selected_id()

        if patient_id is None:
            return

        confirmed = messagebox.askyesno(
            "Confirm Deletion",
            f"Delete patient PAT-{patient_id:04d}?\n\n"
            "This action cannot be undone.",
            parent=self.winfo_toplevel()
        )

        if not confirmed:
            return

        try:

            delete_patient(patient_id)

            if self.selected_patient_id == patient_id:
                self.clear_form()

            self.refresh_table()

            messagebox.showinfo(
                "Success",
                "Patient deleted successfully.",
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

        self.selected_patient_id = None

        for key, widget in self.entries.items():

            if key == "gender":

                widget.set("Select Gender")

            elif key == "blood_group":

                widget.set("Unknown")

            else:

                widget.delete(0, "end")

        self.form_title.configure(
            text="Register New Patient"
        )

        self.save_button.configure(
            text="Register Patient"
        )

    # ==========================================
    # RESET FILTERS
    # ==========================================

    def reset_filters(self):

        self.gender_filter.set("All")
        self.blood_filter.set("All")
        self.search_var.set("")

        self.refresh_table()