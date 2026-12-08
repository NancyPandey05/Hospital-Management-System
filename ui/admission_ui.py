import customtkinter as ctk
import tkinter as tk

from tkinter import ttk, messagebox
from datetime import date

from services.admission_service import (
    add_bed,
    get_all_beds,
    get_available_beds,
    get_bed,
    update_bed,
    update_bed_status,
    delete_bed,
    admit_patient,
    get_all_admissions,
    discharge_patient,
    get_bed_statistics
)

from services.appointment_service import (
    get_patient_options,
    get_doctor_options
)


BED_TYPES = [
    "General",
    "Private",
    "ICU",
    "Emergency"
]


class AdmissionManagementFrame(ctk.CTkFrame):

    def __init__(self, parent):

        super().__init__(
            parent,
            fg_color="transparent"
        )

        self.selected_bed_id = None

        self.bed_entries = {}

        self.patient_options = {}
        self.doctor_options = {}
        self.bed_options = {}

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self.create_header()
        self.create_statistics()
        self.create_tabs()

        self.create_bed_tab()
        self.create_admission_tab()
        self.create_records_tab()

        self.refresh_all()

    # ==========================================
    # HEADER
    # ==========================================

    def create_header(self):

        ctk.CTkLabel(
            self,
            text="Admission & Discharge Management",
            font=("Arial", 26, "bold")
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=10,
            pady=(5, 15)
        )

    # ==========================================
    # BED STATISTICS
    # ==========================================

    def create_statistics(self):

        frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        frame.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=5,
            pady=(0, 15)
        )

        self.stat_labels = {}

        cards = [
            ("total", "Total Beds", "#2563EB"),
            ("available", "Available", "#16A34A"),
            ("occupied", "Occupied", "#D97706"),
            ("maintenance", "Maintenance", "#DC2626")
        ]

        for index, (key, title, color) in enumerate(cards):

            frame.grid_columnconfigure(
                index,
                weight=1
            )

            card = ctk.CTkFrame(
                frame,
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
                text_color="white",
                font=("Arial", 14, "bold")
            ).pack(pady=(12, 3))

            label = ctk.CTkLabel(
                card,
                text="0",
                text_color="white",
                font=("Arial", 30, "bold")
            )

            label.pack(pady=(0, 12))

            self.stat_labels[key] = label

    # ==========================================
    # TABS
    # ==========================================

    def create_tabs(self):

        self.tabs = ctk.CTkTabview(self)

        self.tabs.grid(
            row=2,
            column=0,
            sticky="nsew",
            padx=10,
            pady=5
        )

        self.tabs.add("Bed Management")
        self.tabs.add("Patient Admission")
        self.tabs.add("Admission Records")

        self.bed_tab = self.tabs.tab("Bed Management")

        self.admission_tab = self.tabs.tab(
            "Patient Admission"
        )

        self.records_tab = self.tabs.tab(
            "Admission Records"
        )

        for tab in [
            self.bed_tab,
            self.admission_tab,
            self.records_tab
        ]:

            tab.grid_columnconfigure(0, weight=1)
            tab.grid_rowconfigure(0, weight=1)

    # ==========================================
    # BED MANAGEMENT TAB
    # ==========================================

    def create_bed_tab(self):

        page = ctk.CTkScrollableFrame(
            self.bed_tab,
            fg_color="transparent"
        )

        page.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        page.grid_columnconfigure(0, weight=1)

        form = ctk.CTkFrame(page)

        form.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=8,
            pady=8
        )

        for column in range(4):

            form.grid_columnconfigure(
                column,
                weight=1
            )

        self.bed_form_title = ctk.CTkLabel(
            form,
            text="Register New Bed",
            font=("Arial", 20, "bold")
        )

        self.bed_form_title.grid(
            row=0,
            column=0,
            columnspan=4,
            sticky="w",
            padx=15,
            pady=15
        )

        fields = [
            ("Bed Number *", "bed_number"),
            ("Ward Name *", "ward_name"),
            ("Bed Type *", "bed_type"),
            ("Daily Charge (INR) *", "daily_charge")
        ]

        for column, (title, key) in enumerate(fields):

            ctk.CTkLabel(
                form,
                text=title,
                font=("Arial", 13, "bold")
            ).grid(
                row=1,
                column=column,
                sticky="w",
                padx=10
            )

            if key == "bed_type":

                widget = ctk.CTkOptionMenu(
                    form,
                    values=BED_TYPES,
                    height=36
                )

                widget.set("General")

            else:

                widget = ctk.CTkEntry(
                    form,
                    placeholder_text=title,
                    height=36
                )

            widget.grid(
                row=2,
                column=column,
                sticky="ew",
                padx=10,
                pady=(5, 15)
            )

            self.bed_entries[key] = widget

        buttons = ctk.CTkFrame(
            form,
            fg_color="transparent"
        )

        buttons.grid(
            row=3,
            column=0,
            columnspan=4,
            sticky="w",
            padx=10,
            pady=10
        )

        self.save_bed_button = ctk.CTkButton(
            buttons,
            text="Register Bed",
            command=self.save_bed
        )

        self.save_bed_button.pack(
            side="left",
            padx=5
        )

        ctk.CTkButton(
            buttons,
            text="Clear Form",
            fg_color="#64748B",
            command=self.clear_bed_form
        ).pack(side="left", padx=5)

        # SEARCH AND FILTERS

        filters = ctk.CTkFrame(page)

        filters.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=8,
            pady=8
        )

        filters.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            filters,
            text="Search Beds"
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=10,
            pady=(8, 0)
        )

        self.bed_search = tk.StringVar()

        ctk.CTkEntry(
            filters,
            textvariable=self.bed_search,
            height=35
        ).grid(
            row=1,
            column=0,
            sticky="ew",
            padx=10,
            pady=10
        )

        ctk.CTkLabel(
            filters,
            text="Bed Status"
        ).grid(row=0, column=1)

        self.bed_status_filter = ctk.CTkOptionMenu(
            filters,
            values=[
                "All",
                "Available",
                "Occupied",
                "Maintenance"
            ],
            command=lambda _: self.refresh_beds()
        )

        self.bed_status_filter.grid(
            row=1,
            column=1,
            padx=10
        )

        self.bed_status_filter.set("All")

        ctk.CTkLabel(
            filters,
            text="Bed Type"
        ).grid(row=0, column=2)

        self.bed_type_filter = ctk.CTkOptionMenu(
            filters,
            values=["All"] + BED_TYPES,
            command=lambda _: self.refresh_beds()
        )

        self.bed_type_filter.grid(
            row=1,
            column=2,
            padx=10
        )

        self.bed_type_filter.set("All")

        ctk.CTkButton(
            filters,
            text="Reset Filters",
            command=self.reset_bed_filters
        ).grid(
            row=1,
            column=3,
            padx=10
        )

        # BED TABLE

        table_frame = ctk.CTkFrame(page)

        table_frame.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=8,
            pady=8
        )

        table_frame.grid_columnconfigure(0, weight=1)

        self.bed_count = ctk.CTkLabel(
            table_frame,
            text="Matching Beds: 0",
            font=("Arial", 17, "bold")
        )

        self.bed_count.grid(
            row=0,
            column=0,
            sticky="w",
            padx=15,
            pady=10
        )

        self.bed_table = self.create_table(
            table_frame,
            [
                ("id", "Bed ID", 80),
                ("number", "Bed Number", 130),
                ("ward", "Ward", 160),
                ("type", "Bed Type", 120),
                ("charge", "Daily Charge", 140),
                ("status", "Status", 120)
            ],
            "Beds.Treeview"
        )

        self.bed_table.tag_configure(
            "Available",
            foreground="#15803D"
        )

        self.bed_table.tag_configure(
            "Occupied",
            foreground="#D97706"
        )

        self.bed_table.tag_configure(
            "Maintenance",
            foreground="#DC2626"
        )

        actions = ctk.CTkFrame(
            table_frame,
            fg_color="transparent"
        )

        actions.grid(
            row=3,
            column=0,
            sticky="w",
            padx=10,
            pady=10
        )

        action_buttons = [
            (
                "Edit Bed",
                "#D97706",
                self.edit_bed
            ),
            (
                "Delete Bed",
                "#DC2626",
                self.delete_selected_bed
            ),
            (
                "Maintenance",
                "#DC2626",
                lambda: self.change_bed_status(
                    "Maintenance"
                )
            ),
            (
                "Make Available",
                "#16A34A",
                lambda: self.change_bed_status(
                    "Available"
                )
            ),
            (
                "Refresh",
                "#2563EB",
                self.refresh_all
            )
        ]

        for text, color, command in action_buttons:

            ctk.CTkButton(
                actions,
                text=text,
                fg_color=color,
                width=110,
                command=command
            ).pack(
                side="left",
                padx=4
            )

        self.bed_search.trace_add(
            "write",
            lambda *_: self.refresh_beds()
        )

    # ==========================================
    # PATIENT ADMISSION TAB
    # ==========================================

    def create_admission_tab(self):

        page = ctk.CTkScrollableFrame(
            self.admission_tab,
            fg_color="transparent"
        )

        page.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        page.grid_columnconfigure(0, weight=1)

        form = ctk.CTkFrame(page)

        form.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=10,
            pady=10
        )

        form.grid_columnconfigure(0, weight=1)
        form.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            form,
            text="Admit New Patient",
            font=("Arial", 22, "bold")
        ).grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="w",
            padx=20,
            pady=20
        )

        ctk.CTkLabel(
            form,
            text="Select Patient *"
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=15
        )

        self.patient_menu = ctk.CTkOptionMenu(
            form,
            values=["Select Patient"],
            height=40
        )

        self.patient_menu.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=15,
            pady=(5, 20)
        )

        ctk.CTkLabel(
            form,
            text="Select Doctor *"
        ).grid(
            row=1,
            column=1,
            sticky="w",
            padx=15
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
            padx=15,
            pady=(5, 20)
        )

        ctk.CTkLabel(
            form,
            text="Select Available Bed *"
        ).grid(
            row=3,
            column=0,
            sticky="w",
            padx=15
        )

        self.bed_menu = ctk.CTkOptionMenu(
            form,
            values=["Select Bed"],
            height=40
        )

        self.bed_menu.grid(
            row=4,
            column=0,
            sticky="ew",
            padx=15,
            pady=(5, 20)
        )

        ctk.CTkLabel(
            form,
            text="Admission Date *"
        ).grid(
            row=3,
            column=1,
            sticky="w",
            padx=15
        )

        self.admission_date = ctk.CTkEntry(
            form,
            height=40
        )

        self.admission_date.grid(
            row=4,
            column=1,
            sticky="ew",
            padx=15,
            pady=(5, 20)
        )

        self.admission_date.insert(
            0,
            date.today().isoformat()
        )

        ctk.CTkLabel(
            form,
            text="Admission Reason *"
        ).grid(
            row=5,
            column=0,
            sticky="w",
            padx=15
        )

        self.admission_reason = ctk.CTkEntry(
            form,
            placeholder_text="Enter admission reason",
            height=40
        )

        self.admission_reason.grid(
            row=6,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=15,
            pady=(5, 20)
        )

        actions = ctk.CTkFrame(
            form,
            fg_color="transparent"
        )

        actions.grid(
            row=7,
            column=0,
            columnspan=2,
            sticky="w",
            padx=15,
            pady=15
        )

        ctk.CTkButton(
            actions,
            text="Admit Patient",
            height=40,
            fg_color="#16A34A",
            command=self.save_admission
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            actions,
            text="Clear Form",
            height=40,
            fg_color="#64748B",
            command=self.clear_admission_form
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            actions,
            text="Refresh Options",
            height=40,
            command=self.load_options
        ).pack(side="left", padx=5)

        ctk.CTkLabel(
            page,
            text=(
                "Only available beds and available doctors "
                "can be selected for admission."
            ),
            font=("Arial", 13),
            wraplength=750
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=20,
            pady=10
        )

    # ==========================================
    # ADMISSION RECORDS TAB
    # ==========================================

    def create_records_tab(self):

        page = ctk.CTkScrollableFrame(
            self.records_tab,
            fg_color="transparent"
        )

        page.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        page.grid_columnconfigure(0, weight=1)

        filters = ctk.CTkFrame(page)

        filters.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=10,
            pady=10
        )

        filters.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            filters,
            text="Search Admission Records"
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=15,
            pady=(10, 0)
        )

        self.admission_search = tk.StringVar()

        ctk.CTkEntry(
            filters,
            textvariable=self.admission_search,
            height=38
        ).grid(
            row=1,
            column=0,
            sticky="ew",
            padx=15,
            pady=10
        )

        ctk.CTkLabel(
            filters,
            text="Admission Status"
        ).grid(row=0, column=1)

        self.admission_status_filter = ctk.CTkOptionMenu(
            filters,
            values=[
                "All",
                "Admitted",
                "Discharged"
            ],
            command=lambda _: self.refresh_admissions()
        )

        self.admission_status_filter.grid(
            row=1,
            column=1,
            padx=10
        )

        self.admission_status_filter.set("All")

        ctk.CTkButton(
            filters,
            text="Reset Filters",
            command=self.reset_admission_filters
        ).grid(
            row=1,
            column=2,
            padx=15
        )

        frame = ctk.CTkFrame(page)

        frame.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=10,
            pady=10
        )

        frame.grid_columnconfigure(0, weight=1)

        self.admission_count = ctk.CTkLabel(
            frame,
            text="Matching Admissions: 0",
            font=("Arial", 18, "bold")
        )

        self.admission_count.grid(
            row=0,
            column=0,
            sticky="w",
            padx=15,
            pady=15
        )

        self.admission_table = self.create_table(
            frame,
            [
                ("id", "Admission ID", 110),
                ("patient", "Patient", 150),
                ("doctor", "Doctor", 150),
                ("bed", "Bed Number", 90),
                ("admitted", "Admission Date", 110),
                ("discharged", "Discharge Date", 110),
                ("status", "Status", 100)
            ],
            "Admissions.Treeview"
        )

        self.admission_table.tag_configure(
            "Admitted",
            foreground="#2563EB"
        )

        self.admission_table.tag_configure(
            "Discharged",
            foreground="#15803D"
        )

        actions = ctk.CTkFrame(
            frame,
            fg_color="transparent"
        )

        actions.grid(
            row=3,
            column=0,
            sticky="w",
            padx=10,
            pady=15
        )

        ctk.CTkButton(
            actions,
            text="Discharge Patient",
            fg_color="#16A34A",
            command=self.discharge_selected
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            actions,
            text="Refresh",
            command=self.refresh_all
        ).pack(side="left", padx=5)

        self.admission_search.trace_add(
            "write",
            lambda *_: self.refresh_admissions()
        )

    # ==========================================
    # SHARED TABLE BUILDER
    # ==========================================

    def create_table(self, parent, columns, style_name):

        style = ttk.Style(self)

        style.configure(
            style_name,
            rowheight=32,
            font=("Arial", 11)
        )

        table = ttk.Treeview(
            parent,
            columns=[item[0] for item in columns],
            show="headings",
            height=7,
            selectmode="browse",
            style=style_name
        )

        for key, heading, width in columns:

            table.heading(
                key,
                text=heading
            )

            table.column(
                key,
                width=width,
                minwidth=50,
                anchor="center"
            )

        table.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=(10, 0)
        )

        vertical = ttk.Scrollbar(
            parent,
            orient="vertical",
            command=table.yview
        )

        vertical.grid(
            row=1,
            column=1,
            sticky="ns",
            padx=(0, 10)
        )

        horizontal = ttk.Scrollbar(
            parent,
            orient="horizontal",
            command=table.xview
        )

        horizontal.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=10
        )

        table.configure(
            yscrollcommand=vertical.set,
            xscrollcommand=horizontal.set
        )

        return table

    # ==========================================
    # BED OPERATIONS
    # ==========================================

    def save_bed(self):

        try:

            data = {
                key: widget.get()
                for key, widget in self.bed_entries.items()
            }

            if self.selected_bed_id is None:

                bed_id = add_bed(data)

                self.show_success(
                    f"Bed registered successfully.\n"
                    f"Bed ID: BED-{bed_id:04d}"
                )

            else:

                update_bed(
                    self.selected_bed_id,
                    data
                )

                self.show_success(
                    "Bed details updated successfully."
                )

            self.clear_bed_form()
            self.reset_bed_filters()
            self.refresh_all()

        except Exception as error:

            self.show_error(error)

    def refresh_beds(self):

        if not hasattr(self, "bed_table"):
            return

        beds = get_all_beds(
            search=self.bed_search.get(),
            status=self.bed_status_filter.get(),
            bed_type=self.bed_type_filter.get()
        )

        for item in self.bed_table.get_children():

            self.bed_table.delete(item)

        for bed in beds:

            bed_id = bed["bed_id"]

            self.bed_table.insert(
                "",
                "end",
                iid=str(bed_id),
                values=(
                    f"BED-{bed_id:04d}",
                    bed["bed_number"],
                    bed["ward_name"],
                    bed["bed_type"],
                    f'{bed["daily_charge"]:,.2f}',
                    bed["status"]
                ),
                tags=(bed["status"],)
            )

        self.bed_count.configure(
            text=f"Matching Beds: {len(beds)}"
        )

    def edit_bed(self):

        bed_id = self.get_selected_id(
            self.bed_table,
            "bed"
        )

        if bed_id is None:
            return

        try:

            bed = get_bed(bed_id)

            if bed is None:
                raise ValueError("Bed not found.")

            if bed["status"] == "Occupied":

                raise ValueError(
                    "Occupied bed cannot be edited."
                )

            self.selected_bed_id = bed_id

            for key, widget in self.bed_entries.items():

                if key == "bed_type":

                    widget.set(bed[key])

                else:

                    widget.delete(0, "end")
                    widget.insert(0, str(bed[key]))

            self.bed_form_title.configure(
                text=f"Edit Bed - BED-{bed_id:04d}"
            )

            self.save_bed_button.configure(
                text="Update Bed"
            )

        except Exception as error:

            self.show_error(error)

    def delete_selected_bed(self):

        bed_id = self.get_selected_id(
            self.bed_table,
            "bed"
        )

        if bed_id is None:
            return

        confirmed = messagebox.askyesno(
            "Confirm Deletion",
            "Delete selected bed?",
            parent=self.winfo_toplevel()
        )

        if not confirmed:
            return

        try:

            delete_bed(bed_id)

            if self.selected_bed_id == bed_id:
                self.clear_bed_form()

            self.refresh_all()

            self.show_success(
                "Bed deleted successfully."
            )

        except Exception as error:

            self.show_error(error)

    def change_bed_status(self, status):

        bed_id = self.get_selected_id(
            self.bed_table,
            "bed"
        )

        if bed_id is None:
            return

        try:

            update_bed_status(
                bed_id,
                status
            )

            self.refresh_all()

            self.show_success(
                f"Bed status changed to {status}."
            )

        except Exception as error:

            self.show_error(error)

    def clear_bed_form(self):

        self.selected_bed_id = None

        for key, widget in self.bed_entries.items():

            if key == "bed_type":

                widget.set("General")

            else:

                widget.delete(0, "end")

        self.bed_form_title.configure(
            text="Register New Bed"
        )

        self.save_bed_button.configure(
            text="Register Bed"
        )

    def reset_bed_filters(self):

        self.bed_status_filter.set("All")
        self.bed_type_filter.set("All")
        self.bed_search.set("")

        self.refresh_beds()

    # ==========================================
    # LOAD ADMISSION OPTIONS
    # ==========================================

    def load_options(self):

        current_patient = self.patient_menu.get()
        current_doctor = self.doctor_menu.get()
        current_bed = self.bed_menu.get()

        self.patient_options = {}
        self.doctor_options = {}
        self.bed_options = {}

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
            )

            self.doctor_options[label] = (
                doctor["doctor_id"]
            )

        for bed in get_available_beds():

            label = (
                f'{bed["bed_number"]}'
                f' | {bed["ward_name"]}'
                f' | {bed["bed_type"]}'
            )

            self.bed_options[label] = bed["bed_id"]

        self.patient_menu.configure(
            values=["Select Patient"]
            + list(self.patient_options)
        )

        self.doctor_menu.configure(
            values=["Select Doctor"]
            + list(self.doctor_options)
        )

        self.bed_menu.configure(
            values=["Select Bed"]
            + list(self.bed_options)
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

        self.bed_menu.set(
            current_bed
            if current_bed in self.bed_options
            else "Select Bed"
        )

    # ==========================================
    # ADMIT PATIENT
    # ==========================================

    def save_admission(self):

        try:

            data = {
                "patient_id": self.patient_options.get(
                    self.patient_menu.get()
                ),
                "doctor_id": self.doctor_options.get(
                    self.doctor_menu.get()
                ),
                "bed_id": self.bed_options.get(
                    self.bed_menu.get()
                ),
                "admission_date": self.admission_date.get(),
                "admission_reason": self.admission_reason.get()
            }

            admission_id = admit_patient(data)

            self.show_success(
                "Patient admitted successfully.\n"
                f"Admission ID: ADM-{admission_id:04d}"
            )

            self.clear_admission_form()
            self.reset_admission_filters()
            self.refresh_all()

            self.tabs.set("Admission Records")

        except Exception as error:

            self.show_error(error)

    # ==========================================
    # ADMISSION RECORDS
    # ==========================================

    def refresh_admissions(self):

        if not hasattr(self, "admission_table"):
            return

        records = get_all_admissions(
            search=self.admission_search.get(),
            status=self.admission_status_filter.get()
        )

        for item in self.admission_table.get_children():

            self.admission_table.delete(item)

        for record in records:

            admission_id = record["admission_id"]

            self.admission_table.insert(
                "",
                "end",
                iid=str(admission_id),
                values=(
                    f"ADM-{admission_id:04d}",
                    record["patient_name"],
                    record["doctor_name"],
                    record["bed_number"],
                    record["admission_date"],
                    record["discharge_date"] or "-",
                    record["status"]
                ),
                tags=(record["status"],)
            )

        self.admission_count.configure(
            text=f"Matching Admissions: {len(records)}"
        )

    # ==========================================
    # DISCHARGE PATIENT
    # ==========================================

    def discharge_selected(self):

        admission_id = self.get_selected_id(
            self.admission_table,
            "admission"
        )

        if admission_id is None:
            return

        confirmed = messagebox.askyesno(
            "Confirm Discharge",
            f"Discharge patient ADM-{admission_id:04d}?",
            parent=self.winfo_toplevel()
        )

        if not confirmed:
            return

        try:

            discharge_patient(admission_id)

            self.refresh_all()

            self.show_success(
                "Patient discharged successfully.\n"
                "Allocated bed is now available."
            )

        except Exception as error:

            self.show_error(error)

    def clear_admission_form(self):

        self.patient_menu.set("Select Patient")
        self.doctor_menu.set("Select Doctor")
        self.bed_menu.set("Select Bed")

        self.admission_date.delete(0, "end")

        self.admission_date.insert(
            0,
            date.today().isoformat()
        )

        self.admission_reason.delete(0, "end")

    def reset_admission_filters(self):

        self.admission_status_filter.set("All")
        self.admission_search.set("")

        self.refresh_admissions()

    # ==========================================
    # SHARED HELPERS
    # ==========================================

    def refresh_statistics(self):

        statistics = get_bed_statistics()

        for key, label in self.stat_labels.items():

            label.configure(
                text=str(statistics.get(key, 0))
            )

    def refresh_all(self):

        try:

            self.refresh_statistics()
            self.refresh_beds()
            self.refresh_admissions()
            self.load_options()

        except Exception as error:

            self.show_error(error)

    def get_selected_id(self, table, record_name):

        selected = table.selection()

        if not selected:

            messagebox.showwarning(
                "Selection Required",
                f"Please select a {record_name} record.",
                parent=self.winfo_toplevel()
            )

            return None

        return int(selected[0])

    def show_success(self, message):

        messagebox.showinfo(
            "Success",
            message,
            parent=self.winfo_toplevel()
        )

    def show_error(self, error):

        messagebox.showerror(
            "Error",
            str(error),
            parent=self.winfo_toplevel()
        )