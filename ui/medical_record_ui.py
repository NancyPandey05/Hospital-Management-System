import customtkinter as ctk

from tkinter import ttk, messagebox
from datetime import date

from services.medical_record_service import (
    get_medical_patients,
    get_medical_doctors,
    add_medical_record,
    get_all_medical_records,
    get_medical_record,
    update_medical_record,
    delete_medical_record,
    get_patient_medical_history,
    get_patient_history_summary,
    get_medical_record_statistics
)


class MedicalRecordManagementFrame(ctk.CTkFrame):

    def __init__(self, master):

        super().__init__(
            master,
            fg_color="transparent"
        )

        self.patients = {}
        self.doctors = {}
        self.stat_labels = {}
        self.editing_record_id = None

        self.create_header()
        self.create_statistics()
        self.create_tabs()

        self.load_options()
        self.refresh_data()

    # ==========================================
    # HEADER
    # ==========================================

    def create_header(self):

        ctk.CTkLabel(
            self,
            text="Medical Records Management",
            font=("Arial", 28, "bold")
        ).pack(
            anchor="w",
            padx=15,
            pady=(5, 15)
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
            pady=(0, 20)
        )

        cards = [
            ("Total Records", "#2563EB"),
            ("Patients Treated", "#16A34A"),
            ("Today's Records", "#D97706"),
            ("Doctors Involved", "#7C3AED")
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
                pady=(15, 5)
            )

            value = ctk.CTkLabel(
                card,
                text="0",
                font=("Arial", 28, "bold"),
                text_color="white"
            )

            value.pack(
                pady=(0, 15)
            )

            self.stat_labels[title] = value

    # ==========================================
    # TABS
    # ==========================================

    def create_tabs(self):

        self.tabs = ctk.CTkTabview(self)

        self.tabs.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=(0, 10)
        )

        self.tabs.add("Add Medical Record")
        self.tabs.add("Medical Records")
        self.tabs.add("Patient History")

        self.create_record_form()
        self.create_records_tab()
        self.create_history_tab()

    # ==========================================
    # FORM HELPERS
    # ==========================================

    def create_label(self, parent, text, row, column):

        ctk.CTkLabel(
            parent,
            text=text,
            font=("Arial", 14)
        ).grid(
            row=row,
            column=column,
            sticky="w",
            padx=12,
            pady=(12, 4)
        )

    def create_textbox(
        self,
        parent,
        label,
        row,
        columnspan=2,
        height=100
    ):

        self.create_label(
            parent,
            label,
            row,
            0
        )

        textbox = ctk.CTkTextbox(
            parent,
            height=height,
            font=("Arial", 14)
        )

        textbox.grid(
            row=row + 1,
            column=0,
            columnspan=columnspan,
            sticky="ew",
            padx=12,
            pady=(0, 8)
        )

        return textbox

    # ==========================================
    # ADD MEDICAL RECORD FORM
    # ==========================================

    def create_record_form(self):

        form = ctk.CTkScrollableFrame(
            self.tabs.tab("Add Medical Record")
        )

        form.pack(
            fill="both",
            expand=True
        )

        for column in range(2):

            form.grid_columnconfigure(
                column,
                weight=1,
                uniform="form"
            )

        self.form_title = ctk.CTkLabel(
            form,
            text="Add New Medical Record",
            font=("Arial", 23, "bold")
        )

        self.form_title.grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="w",
            padx=12,
            pady=10
        )

        # PATIENT SELECTION

        self.create_label(
            form,
            "Select Patient *",
            1,
            0
        )

        self.patient_menu = ctk.CTkOptionMenu(
            form,
            values=["Select Patient"],
            height=40,
            command=self.on_patient_selected
        )

        self.patient_menu.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=12,
            pady=5
        )

        # DOCTOR SELECTION

        self.create_label(
            form,
            "Select Doctor *",
            1,
            1
        )

        self.doctor_menu = ctk.CTkOptionMenu(
            form,
            values=["Select Doctor"],
            height=40
        )

        self.doctor_menu.grid(
            row=2,
            column=1,
            sticky="ew",
            padx=12,
            pady=5
        )

        # PATIENT INFORMATION

        self.patient_information = ctk.CTkLabel(
            form,
            text="Select a patient to view basic information.",
            text_color=("#475569", "#CBD5E1"),
            justify="left",
            wraplength=650
        )

        self.patient_information.grid(
            row=3,
            column=0,
            columnspan=2,
            sticky="w",
            padx=12,
            pady=8
        )

        # RECORD DATE

        self.create_label(
            form,
            "Record Date (YYYY-MM-DD) *",
            4,
            0
        )

        self.date_entry = ctk.CTkEntry(
            form,
            height=40
        )

        self.date_entry.grid(
            row=5,
            column=0,
            sticky="ew",
            padx=12,
            pady=5
        )

        self.date_entry.insert(
            0,
            date.today().isoformat()
        )

        ctk.CTkButton(
            form,
            text="Use Today's Date",
            height=40,
            command=self.set_today
        ).grid(
            row=5,
            column=1,
            sticky="ew",
            padx=12,
            pady=5
        )

        # DIAGNOSIS

        self.diagnosis_entry = self.create_textbox(
            form,
            "Diagnosis *",
            6,
            height=90
        )

        # TREATMENT

        self.treatment_entry = self.create_textbox(
            form,
            "Treatment Details",
            8,
            height=110
        )

        # PRESCRIPTION

        self.prescription_entry = self.create_textbox(
            form,
            "Medicine Prescription",
            10,
            height=120
        )

        # NOTES

        self.notes_entry = self.create_textbox(
            form,
            "Additional Medical Notes",
            12,
            height=100
        )

        # ACTION BUTTONS

        buttons = ctk.CTkFrame(
            form,
            fg_color="transparent"
        )

        buttons.grid(
            row=14,
            column=0,
            columnspan=2,
            sticky="w",
            padx=12,
            pady=20
        )

        self.save_button = ctk.CTkButton(
            buttons,
            text="Save Medical Record",
            height=42,
            fg_color="#16A34A",
            hover_color="#15803D",
            command=self.save_record
        )

        self.save_button.pack(
            side="left",
            padx=(0, 10)
        )

        ctk.CTkButton(
            buttons,
            text="Clear Form",
            height=42,
            fg_color="#64748B",
            hover_color="#475569",
            command=self.clear_form
        ).pack(
            side="left",
            padx=(0, 10)
        )

        ctk.CTkButton(
            buttons,
            text="Refresh Options",
            height=42,
            command=self.refresh_options
        ).pack(
            side="left"
        )

    # ==========================================
    # SET TODAY'S DATE
    # ==========================================

    def set_today(self):

        self.date_entry.delete(0, "end")

        self.date_entry.insert(
            0,
            date.today().isoformat()
        )

    # ==========================================
    # LOAD PATIENT AND DOCTOR OPTIONS
    # ==========================================

    def load_options(self):

        self.patients = {}
        self.doctors = {}

        for patient in get_medical_patients():

            label = (
                f"PAT-{patient['patient_id']:04d}"
                f" | {patient['full_name']}"
            )

            self.patients[label] = patient

        for doctor in get_medical_doctors():

            label = (
                f"DOC-{doctor['doctor_id']:04d}"
                f" | {doctor['full_name']}"
            )

            self.doctors[label] = doctor

        patient_labels = list(
            self.patients.keys()
        )

        doctor_labels = list(
            self.doctors.keys()
        )

        self.patient_menu.configure(
            values=["Select Patient"] + patient_labels
        )

        self.doctor_menu.configure(
            values=["Select Doctor"] + doctor_labels
        )

        self.patient_filter.configure(
            values=["All Patients"] + patient_labels
        )

        self.doctor_filter.configure(
            values=["All Doctors"] + doctor_labels
        )

        self.history_patient_menu.configure(
            values=["Select Patient"] + patient_labels
        )

        self.patient_menu.set("Select Patient")
        self.doctor_menu.set("Select Doctor")

        self.patient_filter.set("All Patients")
        self.doctor_filter.set("All Doctors")

        self.history_patient_menu.set(
            "Select Patient"
        )

    # ==========================================
    # REFRESH OPTIONS
    # ==========================================

    def refresh_options(self):

        patient_id = None
        doctor_id = None

        patient = self.patients.get(
            self.patient_menu.get()
        )

        doctor = self.doctors.get(
            self.doctor_menu.get()
        )

        if patient:
            patient_id = patient["patient_id"]

        if doctor:
            doctor_id = doctor["doctor_id"]

        self.load_options()

        for label, patient in self.patients.items():

            if patient["patient_id"] == patient_id:

                self.patient_menu.set(label)

                break

        for label, doctor in self.doctors.items():

            if doctor["doctor_id"] == doctor_id:

                self.doctor_menu.set(label)

                break

        self.on_patient_selected(
            self.patient_menu.get()
        )

        self.refresh_data()

    # ==========================================
    # PATIENT SELECTION
    # ==========================================

    def on_patient_selected(self, value):

        patient = self.patients.get(value)

        if not patient:

            self.patient_information.configure(
                text="Select a patient to view basic information."
            )

            return

        self.patient_information.configure(

            text=(
                f"Gender: {patient['gender']}   |   "
                f"Blood Group: {patient['blood_group'] or 'N/A'}   |   "
                f"Phone: {patient['phone']}"
            )

        )

    # ==========================================
    # SAVE MEDICAL RECORD
    # ==========================================

    def save_record(self):

        patient = self.patients.get(
            self.patient_menu.get()
        )

        doctor = self.doctors.get(
            self.doctor_menu.get()
        )

        if not patient:

            messagebox.showerror(
                "Validation Error",
                "Select a valid patient."
            )

            return

        if not doctor:

            messagebox.showerror(
                "Validation Error",
                "Select a valid doctor."
            )

            return

        diagnosis = self.diagnosis_entry.get(
            "1.0",
            "end"
        ).strip()

        treatment = self.treatment_entry.get(
            "1.0",
            "end"
        ).strip()

        prescription = self.prescription_entry.get(
            "1.0",
            "end"
        ).strip()

        notes = self.notes_entry.get(
            "1.0",
            "end"
        ).strip()

        record_date = self.date_entry.get().strip()

        if not diagnosis:

            messagebox.showerror(
                "Validation Error",
                "Diagnosis is required."
            )

            return

        if self.editing_record_id is None:

            success, message = add_medical_record(

                patient_id=patient["patient_id"],

                doctor_id=doctor["doctor_id"],

                diagnosis=diagnosis,

                treatment=treatment,

                prescription=prescription,

                notes=notes,

                record_date=record_date

            )

            success_message = (
                "Medical record saved successfully.\n\n"
                f"Record ID: {message}"
            )

        else:

            success, message = update_medical_record(

                record_id=self.editing_record_id,

                patient_id=patient["patient_id"],

                doctor_id=doctor["doctor_id"],

                diagnosis=diagnosis,

                treatment=treatment,

                prescription=prescription,

                notes=notes,

                record_date=record_date

            )

            success_message = message

        if success:

            messagebox.showinfo(
                "Success",
                success_message
            )

            self.clear_form()

            self.reset_filters()

            self.refresh_data()

            self.tabs.set("Medical Records")

        else:

            messagebox.showerror(
                "Medical Record Error",
                message
            )

    # ==========================================
    # CLEAR FORM
    # ==========================================

    def clear_form(self):

        self.editing_record_id = None

        self.patient_menu.set(
            "Select Patient"
        )

        self.doctor_menu.set(
            "Select Doctor"
        )

        self.on_patient_selected(
            "Select Patient"
        )

        self.set_today()

        for textbox in (

            self.diagnosis_entry,
            self.treatment_entry,
            self.prescription_entry,
            self.notes_entry

        ):

            textbox.delete("1.0", "end")

        self.form_title.configure(
            text="Add New Medical Record"
        )

        self.save_button.configure(
            text="Save Medical Record"
        )

    # ==========================================
    # TABLE HELPER
    # ==========================================

    def create_table(self, parent):

        table_frame = ctk.CTkFrame(parent)

        table_frame.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=8
        )

        columns = (
            "record_id",
            "patient",
            "doctor",
            "diagnosis",
            "record_date"
        )

        table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse"
        )

        headings = {
            "record_id": "Record ID",
            "patient": "Patient Name",
            "doctor": "Doctor Name",
            "diagnosis": "Diagnosis",
            "record_date": "Record Date"
        }

        widths = {
            "record_id": 100,
            "patient": 170,
            "doctor": 170,
            "diagnosis": 220,
            "record_date": 110
        }

        for column in columns:

            table.heading(
                column,
                text=headings[column]
            )

            table.column(
                column,
                width=widths[column],
                minwidth=80,
                anchor="center"
            )

        vertical = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=table.yview
        )

        horizontal = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=table.xview
        )

        table.configure(
            yscrollcommand=vertical.set,
            xscrollcommand=horizontal.set
        )

        table.grid(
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

        table_frame.grid_rowconfigure(
            0,
            weight=1
        )

        table_frame.grid_columnconfigure(
            0,
            weight=1
        )

        return table

    # ==========================================
    # MEDICAL RECORDS TAB
    # ==========================================

    def create_records_tab(self):

        parent = self.tabs.tab(
            "Medical Records"
        )

        filters = ctk.CTkFrame(parent)

        filters.pack(
            fill="x",
            padx=10,
            pady=10
        )

        self.search_entry = ctk.CTkEntry(
            filters,
            placeholder_text="Search medical records...",
            height=38
        )

        self.search_entry.pack(
            fill="x",
            padx=10,
            pady=(10, 5)
        )

        self.search_entry.bind(
            "<KeyRelease>",
            lambda event: self.load_records()
        )

        filter_row = ctk.CTkFrame(
            filters,
            fg_color="transparent"
        )

        filter_row.pack(
            fill="x",
            padx=5,
            pady=(5, 10)
        )

        self.patient_filter = ctk.CTkOptionMenu(

            filter_row,

            values=["All Patients"],

            command=lambda value: self.load_records()

        )

        self.patient_filter.pack(
            side="left",
            fill="x",
            expand=True,
            padx=5
        )

        self.doctor_filter = ctk.CTkOptionMenu(

            filter_row,

            values=["All Doctors"],

            command=lambda value: self.load_records()

        )

        self.doctor_filter.pack(
            side="left",
            fill="x",
            expand=True,
            padx=5
        )

        self.date_filter = ctk.CTkEntry(
            filter_row,
            placeholder_text="YYYY-MM-DD",
            width=120
        )

        self.date_filter.pack(
            side="left",
            padx=5
        )

        self.date_filter.bind(
            "<Return>",
            lambda event: self.load_records()
        )

        ctk.CTkButton(
            filter_row,
            text="Apply",
            width=65,
            command=self.load_records
        ).pack(
            side="left",
            padx=5
        )

        ctk.CTkButton(
            filter_row,
            text="Reset",
            width=65,
            fg_color="#64748B",
            command=self.reset_filters
        ).pack(
            side="left",
            padx=5
        )

        self.record_count = ctk.CTkLabel(
            parent,
            text="Matching Records: 0",
            font=("Arial", 16, "bold")
        )

        self.record_count.pack(
            anchor="w",
            padx=15,
            pady=5
        )

        self.record_table = self.create_table(
            parent
        )

        self.record_table.bind(
            "<Double-1>",
            lambda event: self.view_selected_record()
        )

        buttons = ctk.CTkFrame(
            parent,
            fg_color="transparent"
        )

        buttons.pack(
            fill="x",
            padx=10,
            pady=12
        )

        ctk.CTkButton(
            buttons,
            text="View Record",
            command=self.view_selected_record
        ).pack(
            side="left",
            padx=5
        )

        ctk.CTkButton(
            buttons,
            text="Edit Record",
            fg_color="#D97706",
            hover_color="#B45309",
            command=self.edit_record
        ).pack(
            side="left",
            padx=5
        )

        ctk.CTkButton(
            buttons,
            text="Delete Record",
            fg_color="#DC2626",
            hover_color="#B91C1C",
            command=self.delete_record
        ).pack(
            side="left",
            padx=5
        )

        ctk.CTkButton(
            buttons,
            text="Refresh",
            command=self.refresh_data
        ).pack(
            side="left",
            padx=5
        )

    # ==========================================
    # FILL TABLE
    # ==========================================

    def fill_table(self, table, records):

        for item in table.get_children():

            table.delete(item)

        for record in records:

            diagnosis = record["diagnosis"]

            if len(diagnosis) > 80:

                diagnosis = diagnosis[:77] + "..."

            table.insert(

                "",
                "end",

                iid=str(record["record_id"]),

                values=(

                    f"MED-{record['record_id']:04d}",

                    record["patient_name"],

                    record["doctor_name"],

                    diagnosis,

                    record["record_date"]

                )

            )

    # ==========================================
    # LOAD MEDICAL RECORDS
    # ==========================================

    def load_records(self):

        patient = self.patients.get(
            self.patient_filter.get()
        )

        doctor = self.doctors.get(
            self.doctor_filter.get()
        )

        filter_date = self.date_filter.get().strip()

        if filter_date:

            try:

                filter_date = date.fromisoformat(
                    filter_date
                ).isoformat()

            except ValueError:

                messagebox.showerror(
                    "Invalid Date",
                    "Enter date in YYYY-MM-DD format."
                )

                return

        records = get_all_medical_records(

            search=self.search_entry.get(),

            patient_id=(
                patient["patient_id"]
                if patient else None
            ),

            doctor_id=(
                doctor["doctor_id"]
                if doctor else None
            ),

            date_filter=filter_date or None

        )

        self.fill_table(
            self.record_table,
            records
        )

        self.record_count.configure(
            text=f"Matching Records: {len(records)}"
        )

    # ==========================================
    # RESET FILTERS
    # ==========================================

    def reset_filters(self):

        self.search_entry.delete(0, "end")

        self.date_filter.delete(0, "end")

        self.patient_filter.set("All Patients")

        self.doctor_filter.set("All Doctors")

        self.load_records()

    # ==========================================
    # SELECTED RECORD ID
    # ==========================================

    def get_selected_record_id(self, table):

        selected = table.selection()

        if not selected:

            messagebox.showwarning(
                "Select Medical Record",
                "Please select a medical record first."
            )

            return None

        return int(selected[0])

    # ==========================================
    # VIEW SELECTED RECORD
    # ==========================================

    def view_selected_record(self):

        record_id = self.get_selected_record_id(
            self.record_table
        )

        if record_id is not None:

            self.show_record_details(record_id)

    # ==========================================
    # VIEW COMPLETE MEDICAL RECORD
    # ==========================================

    def show_record_details(self, record_id):

        record = get_medical_record(record_id)

        if not record:

            messagebox.showerror(
                "Error",
                "Medical record not found."
            )

            return

        window = ctk.CTkToplevel(self)

        window.title(
            f"Medical Record MED-{record_id:04d}"
        )

        window.geometry("700x650")

        window.transient(
            self.winfo_toplevel()
        )

        window.grab_set()

        ctk.CTkLabel(
            window,
            text="Patient Medical Record",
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

            f"Record ID: MED-{record_id:04d}\n"

            f"Record Date: {record['record_date']}\n\n"

            "PATIENT INFORMATION\n"

            "====================================\n"

            f"Patient ID: PAT-{record['patient_id']:04d}\n"

            f"Patient Name: {record['patient_name']}\n"

            f"Gender: {record['gender']}\n"

            f"Blood Group: {record['blood_group'] or 'N/A'}\n"

            f"Phone: {record['phone']}\n\n"

            "DOCTOR INFORMATION\n"

            "====================================\n"

            f"Doctor: {record['doctor_name']}\n"

            f"Specialization: {record['specialization']}\n\n"

            "DIAGNOSIS\n"

            "====================================\n"

            f"{record['diagnosis']}\n\n"

            "TREATMENT\n"

            "====================================\n"

            f"{record['treatment'] or 'Not provided'}\n\n"

            "PRESCRIPTION\n"

            "====================================\n"

            f"{record['prescription'] or 'Not provided'}\n\n"

            "ADDITIONAL NOTES\n"

            "====================================\n"

            f"{record['notes'] or 'Not provided'}\n"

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
            text="Close Record",
            command=window.destroy
        ).pack(
            pady=15
        )

    # ==========================================
    # EDIT MEDICAL RECORD
    # ==========================================

    def edit_record(self):

        record_id = self.get_selected_record_id(
            self.record_table
        )

        if record_id is None:

            return

        record = get_medical_record(
            record_id
        )

        if not record:

            messagebox.showerror(
                "Error",
                "Medical record not found."
            )

            return

        self.clear_form()

        self.editing_record_id = record_id

        for label, patient in self.patients.items():

            if patient["patient_id"] == record["patient_id"]:

                self.patient_menu.set(label)

                self.on_patient_selected(label)

                break

        for label, doctor in self.doctors.items():

            if doctor["doctor_id"] == record["doctor_id"]:

                self.doctor_menu.set(label)

                break

        self.date_entry.delete(0, "end")

        self.date_entry.insert(
            0,
            record["record_date"]
        )

        fields = [

            (
                self.diagnosis_entry,
                record["diagnosis"]
            ),

            (
                self.treatment_entry,
                record["treatment"]
            ),

            (
                self.prescription_entry,
                record["prescription"]
            ),

            (
                self.notes_entry,
                record["notes"]
            )

        ]

        for textbox, value in fields:

            textbox.delete("1.0", "end")

            textbox.insert(
                "1.0",
                value or ""
            )

        self.form_title.configure(

            text=(
                f"Edit Medical Record MED-{record_id:04d}"
            )

        )

        self.save_button.configure(
            text="Update Medical Record"
        )

        self.tabs.set(
            "Add Medical Record"
        )

    # ==========================================
    # DELETE MEDICAL RECORD
    # ==========================================

    def delete_record(self):

        record_id = self.get_selected_record_id(
            self.record_table
        )

        if record_id is None:

            return

        confirmed = messagebox.askyesno(

            "Confirm Delete",

            f"Delete medical record MED-{record_id:04d}?\n\n"
            "This action cannot be undone."

        )

        if not confirmed:

            return

        success, message = delete_medical_record(
            record_id
        )

        if success:

            messagebox.showinfo(
                "Success",
                message
            )

            if self.editing_record_id == record_id:

                self.clear_form()

            self.refresh_data()

        else:

            messagebox.showerror(
                "Delete Error",
                message
            )

    # ==========================================
    # PATIENT HISTORY TAB
    # ==========================================

    def create_history_tab(self):

        parent = self.tabs.tab(
            "Patient History"
        )

        ctk.CTkLabel(
            parent,
            text="Patient Medical History",
            font=("Arial", 23, "bold")
        ).pack(
            anchor="w",
            padx=15,
            pady=15
        )

        selection_frame = ctk.CTkFrame(parent)

        selection_frame.pack(
            fill="x",
            padx=10,
            pady=5
        )

        self.history_patient_menu = ctk.CTkOptionMenu(

            selection_frame,

            values=["Select Patient"],

            height=40,

            command=self.load_patient_history

        )

        self.history_patient_menu.pack(
            side="left",
            fill="x",
            expand=True,
            padx=10,
            pady=10
        )

        ctk.CTkButton(

            selection_frame,

            text="Refresh History",

            command=lambda: self.load_patient_history(
                self.history_patient_menu.get()
            )

        ).pack(
            side="left",
            padx=10
        )

        self.history_summary = ctk.CTkLabel(
            parent,
            text="Select a patient to view medical history.",
            font=("Arial", 15),
            justify="left"
        )

        self.history_summary.pack(
            anchor="w",
            padx=15,
            pady=15
        )

        self.history_table = self.create_table(
            parent
        )

        self.history_table.bind(
            "<Double-1>",
            lambda event: self.view_history_record()
        )

        ctk.CTkButton(
            parent,
            text="View Selected Record",
            command=self.view_history_record
        ).pack(
            anchor="w",
            padx=15,
            pady=12
        )

    # ==========================================
    # LOAD PATIENT HISTORY
    # ==========================================

    def load_patient_history(self, value):

        patient = self.patients.get(value)

        if not patient:

            self.fill_table(
                self.history_table,
                []
            )

            self.history_summary.configure(

                text="Select a patient to view medical history."

            )

            return

        patient_id = patient["patient_id"]

        records = get_patient_medical_history(
            patient_id
        )

        summary = get_patient_history_summary(
            patient_id
        )

        self.history_summary.configure(

            text=(

                f"Patient: {patient['full_name']}\n"

                f"Total Records: {summary['total_records']}   |   "

                f"Doctors Consulted: {summary['doctors_consulted']}\n"

                f"First Visit: {summary['first_visit'] or 'N/A'}   |   "

                f"Latest Visit: {summary['latest_visit'] or 'N/A'}"

            )

        )

        self.fill_table(
            self.history_table,
            records
        )

    # ==========================================
    # VIEW HISTORY RECORD
    # ==========================================

    def view_history_record(self):

        record_id = self.get_selected_record_id(
            self.history_table
        )

        if record_id is not None:

            self.show_record_details(record_id)

    # ==========================================
    # REFRESH STATISTICS
    # ==========================================

    def refresh_statistics(self):

        stats = get_medical_record_statistics()

        mapping = {

            "Total Records": "total_records",

            "Patients Treated": "patients_treated",

            "Today's Records": "todays_records",

            "Doctors Involved": "doctors_involved"

        }

        for label, key in mapping.items():

            self.stat_labels[label].configure(
                text=str(stats[key])
            )

    # ==========================================
    # REFRESH COMPLETE DATA
    # ==========================================

    def refresh_data(self):

        self.refresh_statistics()

        self.load_records()

        self.load_patient_history(
            self.history_patient_menu.get()
        )