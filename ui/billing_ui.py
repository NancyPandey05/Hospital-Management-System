import customtkinter as ctk

from tkinter import ttk, messagebox
from datetime import date

from ui.payment_history_ui import PaymentHistoryFrame

from services.billing_service import (
    get_billing_patients,
    get_billing_doctors,
    get_patient_admissions,
    calculate_bed_days,
    calculate_bill,
    create_bill,
    get_all_bills,
    get_bill,
    record_payment,
    get_billing_statistics
)


class BillingManagementFrame(ctk.CTkFrame):

    def __init__(self, master):

        super().__init__(master, fg_color="transparent")

        self.patients = {}
        self.doctors = {}
        self.admissions = {}
        self.entries = {}
        self.stat_labels = {}

        self.selected_bill_id = None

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
            text="Billing Management",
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
            ("Total Bills", "#2563EB"),
            ("Total Collected", "#16A34A"),
            ("Outstanding Amount", "#D97706"),
            ("Unsettled Bills", "#DC2626")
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
                pady=(15, 4)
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

        self.tabs.add("Generate Bill")
        self.tabs.add("Billing Records")
        self.tabs.add("Payment Management")
        self.tabs.add("Payment History")

        self.create_bill_form()
        self.create_records_tab()
        self.create_payment_tab()

        self.payment_history_frame = PaymentHistoryFrame(
            self.tabs.tab("Payment History")
        )

        self.payment_history_frame.pack(
            fill="both",
            expand=True
        )

    # ==========================================
    # FORM FIELD HELPER
    # ==========================================

    def create_entry(
        self,
        parent,
        label,
        key,
        row,
        column,
        default=""
    ):

        frame = ctk.CTkFrame(
            parent,
            fg_color="transparent"
        )

        frame.grid(
            row=row,
            column=column,
            sticky="ew",
            padx=12,
            pady=8
        )

        ctk.CTkLabel(
            frame,
            text=label
        ).pack(anchor="w")

        entry = ctk.CTkEntry(
            frame,
            height=38
        )

        entry.pack(
            fill="x",
            pady=(4, 0)
        )

        if default != "":
            entry.insert(0, default)

        self.entries[key] = entry

        return entry

    # ==========================================
    # SET ENTRY VALUE
    # ==========================================

    def set_entry(self, key, value):

        entry = self.entries[key]

        original_state = entry.cget("state")

        entry.configure(state="normal")
        entry.delete(0, "end")
        entry.insert(0, str(value))
        entry.configure(state=original_state)

    # ==========================================
    # DROPDOWN HELPER
    # ==========================================

    def create_dropdown(
        self,
        parent,
        label,
        values,
        row,
        column,
        command=None
    ):

        frame = ctk.CTkFrame(
            parent,
            fg_color="transparent"
        )

        frame.grid(
            row=row,
            column=column,
            sticky="ew",
            padx=12,
            pady=8
        )

        ctk.CTkLabel(
            frame,
            text=label
        ).pack(anchor="w")

        menu = ctk.CTkOptionMenu(
            frame,
            values=values,
            height=38,
            command=command
        )

        menu.pack(
            fill="x",
            pady=(4, 0)
        )

        return menu

    # ==========================================
    # GENERATE BILL FORM
    # ==========================================

    def create_bill_form(self):

        self.form = ctk.CTkScrollableFrame(
            self.tabs.tab("Generate Bill")
        )

        self.form.pack(
            fill="both",
            expand=True
        )

        for column in range(2):

            self.form.grid_columnconfigure(
                column,
                weight=1,
                uniform="form"
            )

        ctk.CTkLabel(
            self.form,
            text="Generate New Bill",
            font=("Arial", 23, "bold")
        ).grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="w",
            padx=12,
            pady=10
        )

        # BILLING TYPE

        self.billing_type = self.create_dropdown(
            self.form,
            "Billing Type",
            ["OPD", "IPD"],
            1,
            0,
            self.on_billing_type_changed
        )

        # PATIENT

        self.patient_menu = self.create_dropdown(
            self.form,
            "Select Patient *",
            ["Select Patient"],
            1,
            1,
            self.on_patient_changed
        )

        # DOCTOR

        self.doctor_menu = self.create_dropdown(
            self.form,
            "Select Doctor",
            ["Select Doctor"],
            2,
            0,
            self.on_doctor_changed
        )

        # ADMISSION

        self.admission_menu = self.create_dropdown(
            self.form,
            "Select Admission (IPD)",
            ["Select Admission"],
            2,
            1,
            self.on_admission_changed
        )

        # BILL DATE

        self.create_entry(
            self.form,
            "Bill Date",
            "bill_date",
            3,
            0,
            date.today().isoformat()
        )

        # DESCRIPTION

        self.create_entry(
            self.form,
            "Bill Description *",
            "description",
            3,
            1
        )

        # CONSULTATION CHARGE

        self.create_entry(
            self.form,
            "Consultation Charge (₹)",
            "consultation_charge",
            4,
            0,
            "0"
        )

        # BED DAYS

        self.create_entry(
            self.form,
            "Bed Days",
            "bed_days",
            4,
            1,
            "0"
        )

        # BED DAILY CHARGE

        self.create_entry(
            self.form,
            "Bed Daily Charge (₹)",
            "bed_daily_charge",
            5,
            0,
            "0"
        )

        # MEDICINE CHARGE

        self.create_entry(
            self.form,
            "Medicine Charge (₹)",
            "medicine_charge",
            5,
            1,
            "0"
        )

        # TREATMENT CHARGE

        self.create_entry(
            self.form,
            "Treatment Charge (₹)",
            "treatment_charge",
            6,
            0,
            "0"
        )

        # OTHER CHARGES

        self.create_entry(
            self.form,
            "Other Charges (₹)",
            "other_charge",
            6,
            1,
            "0"
        )

        # DISCOUNT

        self.create_entry(
            self.form,
            "Discount Amount (₹)",
            "discount_amount",
            7,
            0,
            "0"
        )

        # PAID AMOUNT

        self.create_entry(
            self.form,
            "Paid Amount (₹)",
            "paid_amount",
            7,
            1,
            "0"
        )

        # PAYMENT METHOD

        self.payment_method = self.create_dropdown(
            self.form,
            "Payment Method",
            [
                "Select Method",
                "Cash",
                "UPI",
                "Card",
                "Bank Transfer"
            ],
            8,
            0
        )

        # NOTES

        self.create_entry(
            self.form,
            "Notes",
            "notes",
            8,
            1
        )

        # ======================================
        # BILL CALCULATION SUMMARY
        # ======================================

        summary = ctk.CTkFrame(
            self.form,
            corner_radius=12
        )

        summary.grid(
            row=9,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=12,
            pady=15
        )

        self.summary_labels = {}

        summary_items = [
            "Subtotal",
            "Bed Charges",
            "Discount",
            "Final Amount",
            "Paid Amount",
            "Balance Amount",
            "Payment Status"
        ]

        for index, title in enumerate(summary_items):

            ctk.CTkLabel(
                summary,
                text=title,
                font=("Arial", 15, "bold")
            ).grid(
                row=index,
                column=0,
                sticky="w",
                padx=20,
                pady=6
            )

            value = ctk.CTkLabel(
                summary,
                text=(
                    "Pending"
                    if title == "Payment Status"
                    else "₹0.00"
                ),
                font=("Arial", 15, "bold")
            )

            value.grid(
                row=index,
                column=1,
                sticky="e",
                padx=20,
                pady=6
            )

            self.summary_labels[title] = value

        summary.grid_columnconfigure(
            1,
            weight=1
        )

        self.calculation_error = ctk.CTkLabel(
            self.form,
            text="",
            text_color="#DC2626",
            wraplength=650
        )

        self.calculation_error.grid(
            row=10,
            column=0,
            columnspan=2,
            pady=5
        )

        # ======================================
        # FORM BUTTONS
        # ======================================

        buttons = ctk.CTkFrame(
            self.form,
            fg_color="transparent"
        )

        buttons.grid(
            row=11,
            column=0,
            columnspan=2,
            sticky="w",
            padx=12,
            pady=15
        )

        ctk.CTkButton(
            buttons,
            text="Calculate Bill",
            height=42,
            command=self.calculate_current_bill
        ).pack(
            side="left",
            padx=(0, 10)
        )

        ctk.CTkButton(
            buttons,
            text="Generate Bill",
            height=42,
            fg_color="#16A34A",
            hover_color="#15803D",
            command=self.save_bill
        ).pack(
            side="left",
            padx=(0, 10)
        )

        ctk.CTkButton(
            buttons,
            text="Clear Form",
            height=42,
            fg_color="#64748B",
            command=self.clear_form
        ).pack(side="left")

        # ======================================
        # LIVE BILL CALCULATION
        # ======================================

        for key in (
            "consultation_charge",
            "medicine_charge",
            "treatment_charge",
            "other_charge",
            "discount_amount",
            "paid_amount"
        ):

            self.entries[key].bind(
                "<KeyRelease>",
                self.live_calculation
            )

        self.entries["bed_days"].configure(
            state="disabled"
        )

        self.entries["bed_daily_charge"].configure(
            state="disabled"
        )

        self.admission_menu.configure(
            state="disabled"
        )

    # ==========================================
    # LOAD PATIENTS AND DOCTORS
    # ==========================================

    def load_options(self):

        self.patients = {}

        for patient in get_billing_patients():

            label = (
                f"PAT-{patient['patient_id']:04d}"
                f" | {patient['full_name']}"
            )

            self.patients[label] = patient

        self.patient_menu.configure(
            values=["Select Patient"] +
            list(self.patients.keys())
        )

        self.patient_menu.set("Select Patient")

        self.doctors = {}

        for doctor in get_billing_doctors():

            label = (
                f"DOC-{doctor['doctor_id']:04d}"
                f" | {doctor['full_name']}"
            )

            self.doctors[label] = doctor

        self.doctor_menu.configure(
            values=["Select Doctor"] +
            list(self.doctors.keys())
        )

        self.doctor_menu.set("Select Doctor")

    # ==========================================
    # BILLING TYPE CHANGE
    # ==========================================

    def on_billing_type_changed(self, value):

        self.set_entry("bed_days", 0)
        self.set_entry("bed_daily_charge", 0)
        self.set_entry("consultation_charge", 0)

        self.doctor_menu.set("Select Doctor")

        self.admission_menu.set("Select Admission")

        self.admissions = {}

        if value == "IPD":

            self.admission_menu.configure(
                state="normal"
            )

            self.doctor_menu.configure(
                state="disabled"
            )

            self.load_admissions()

        else:

            self.admission_menu.configure(
                state="disabled",
                values=["Select Admission"]
            )

            self.doctor_menu.configure(
                state="normal"
            )

        self.calculate_current_bill(
            show_error=False
        )

    # ==========================================
    # PATIENT CHANGE
    # ==========================================

    def on_patient_changed(self, value):

        if self.billing_type.get() == "IPD":

            self.set_entry("bed_days", 0)
            self.set_entry("bed_daily_charge", 0)
            self.set_entry("consultation_charge", 0)

            self.doctor_menu.set("Select Doctor")

            self.load_admissions()

        self.calculate_current_bill(
            show_error=False
        )

    # ==========================================
    # LOAD DISCHARGED ADMISSIONS
    # ==========================================

    def load_admissions(self):

        self.admissions = {}

        patient = self.patients.get(
            self.patient_menu.get()
        )

        if patient:

            rows = get_patient_admissions(
                patient["patient_id"]
            )

            for admission in rows:

                if admission["status"] != "Discharged":
                    continue

                label = (
                    f"ADM-{admission['admission_id']:04d}"
                    f" | {admission['bed_number']}"
                    f" | {admission['admission_date']}"
                )

                self.admissions[label] = admission

        self.admission_menu.configure(
            values=["Select Admission"] +
            list(self.admissions.keys())
        )

        self.admission_menu.set("Select Admission")

    # ==========================================
    # DOCTOR CHANGE
    # ==========================================

    def on_doctor_changed(self, value):

        doctor = self.doctors.get(value)

        fee = (
            doctor["consultation_fee"]
            if doctor else 0
        )

        self.set_entry(
            "consultation_charge",
            fee
        )

        self.calculate_current_bill(
            show_error=False
        )

    # ==========================================
    # ADMISSION CHANGE
    # ==========================================

    def on_admission_changed(self, value):

        admission = self.admissions.get(value)

        if not admission:

            self.set_entry("bed_days", 0)
            self.set_entry("bed_daily_charge", 0)
            self.set_entry("consultation_charge", 0)

            self.doctor_menu.set("Select Doctor")

            self.calculate_current_bill(
                show_error=False
            )

            return

        try:

            days = calculate_bed_days(
                admission["admission_date"],
                admission["discharge_date"]
            )

            self.set_entry(
                "bed_days",
                days
            )

            self.set_entry(
                "bed_daily_charge",
                admission["daily_charge"]
            )

            self.set_entry(
                "consultation_charge",
                admission["consultation_fee"]
            )

            for label, doctor in self.doctors.items():

                if doctor["doctor_id"] == admission["doctor_id"]:

                    self.doctor_menu.set(label)

                    break

            self.calculate_current_bill(
                show_error=False
            )

        except ValueError as error:

            messagebox.showerror(
                "Admission Error",
                str(error)
            )

    # ==========================================
    # LIVE CALCULATION
    # ==========================================

    def live_calculation(self, event=None):

        self.calculate_current_bill(
            show_error=False
        )

    # ==========================================
    # AUTOMATIC BILL CALCULATION
    # ==========================================

    def calculate_current_bill(
        self,
        show_error=True
    ):

        try:

            result = calculate_bill(

                consultation_charge=self.entries[
                    "consultation_charge"
                ].get(),

                bed_days=self.entries[
                    "bed_days"
                ].get() or "0",

                bed_daily_charge=self.entries[
                    "bed_daily_charge"
                ].get(),

                medicine_charge=self.entries[
                    "medicine_charge"
                ].get(),

                treatment_charge=self.entries[
                    "treatment_charge"
                ].get(),

                other_charge=self.entries[
                    "other_charge"
                ].get(),

                discount_amount=self.entries[
                    "discount_amount"
                ].get(),

                paid_amount=self.entries[
                    "paid_amount"
                ].get()

            )

            mapping = {
                "Subtotal": "subtotal",
                "Bed Charges": "bed_charge",
                "Discount": "discount_amount",
                "Final Amount": "total_amount",
                "Paid Amount": "paid_amount",
                "Balance Amount": "balance_amount"
            }

            for label, key in mapping.items():

                self.summary_labels[label].configure(
                    text=f"₹{result[key]:,.2f}"
                )

            self.summary_labels[
                "Payment Status"
            ].configure(
                text=result["payment_status"]
            )

            self.calculation_error.configure(
                text=""
            )

            return result

        except ValueError as error:

            for label in self.summary_labels.values():

                label.configure(text="—")

            self.calculation_error.configure(
                text=str(error)
            )

            if show_error:

                messagebox.showerror(
                    "Calculation Error",
                    str(error)
                )

            return None

    # ==========================================
    # SAVE BILL
    # ==========================================

    def save_bill(self):

        patient = self.patients.get(
            self.patient_menu.get()
        )

        if not patient:

            messagebox.showerror(
                "Validation Error",
                "Select a valid patient."
            )

            return

        result = self.calculate_current_bill()

        if result is None:
            return

        doctor = self.doctors.get(
            self.doctor_menu.get()
        )

        admission = self.admissions.get(
            self.admission_menu.get()
        )

        if self.billing_type.get() == "IPD" and not admission:

            messagebox.showerror(
                "Validation Error",
                "Select a discharged admission."
            )

            return

        description = self.entries[
            "description"
        ].get().strip()

        if not description:

            messagebox.showerror(
                "Validation Error",
                "Bill description is required."
            )

            return

        if (
            result["paid_amount"] > 0
            and self.payment_method.get() == "Select Method"
        ):

            messagebox.showerror(
                "Validation Error",
                "Select a payment method."
            )

            return

        confirmed = messagebox.askyesno(
            "Confirm Billing",
            f"Generate bill for {patient['full_name']}?\n\n"
            f"Total: ₹{result['total_amount']:,.2f}\n"
            f"Paid: ₹{result['paid_amount']:,.2f}\n"
            f"Balance: ₹{result['balance_amount']:,.2f}"
        )

        if not confirmed:
            return

        success, message = create_bill(

            patient_id=patient["patient_id"],

            description=description,

            billing_type=self.billing_type.get(),

            doctor_id=(
                doctor["doctor_id"]
                if doctor else None
            ),

            admission_id=(
                admission["admission_id"]
                if admission else None
            ),

            consultation_charge=result[
                "consultation_charge"
            ],

            bed_days=result["bed_days"],

            bed_daily_charge=result[
                "bed_daily_charge"
            ],

            medicine_charge=result[
                "medicine_charge"
            ],

            treatment_charge=result[
                "treatment_charge"
            ],

            other_charge=result[
                "other_charge"
            ],

            discount_amount=result[
                "discount_amount"
            ],

            paid_amount=result[
                "paid_amount"
            ],

            payment_method=self.payment_method.get(),

            notes=self.entries["notes"].get(),

            bill_date=self.entries["bill_date"].get()

        )

        if success:

            messagebox.showinfo(
                "Success",
                "Bill generated successfully.\n\n"
                f"Bill ID: {message}"
            )

            self.clear_form()
            self.refresh_data()

            self.tabs.set("Billing Records")

        else:

            messagebox.showerror(
                "Billing Error",
                message
            )

    # ==========================================
    # CLEAR FORM
    # ==========================================

    def clear_form(self):

        self.billing_type.set("OPD")

        self.patient_menu.set("Select Patient")

        self.doctor_menu.set("Select Doctor")

        self.payment_method.set("Select Method")

        self.on_billing_type_changed("OPD")

        for key in self.entries:

            if key == "bill_date":

                value = date.today().isoformat()

            elif key in ("description", "notes"):

                value = ""

            else:

                value = "0"

            self.set_entry(key, value)

        self.calculate_current_bill(
            show_error=False
        )

    # ==========================================
    # BILLING RECORDS TAB
    # ==========================================

    def create_records_tab(self):

        parent = self.tabs.tab("Billing Records")

        filters = ctk.CTkFrame(parent)

        filters.pack(
            fill="x",
            padx=10,
            pady=10
        )

        # SEARCH

        self.search_entry = ctk.CTkEntry(
            filters,
            placeholder_text="Search bill or patient...",
            height=38
        )

        self.search_entry.pack(
            side="left",
            fill="x",
            expand=True,
            padx=8,
            pady=10
        )

        self.search_entry.bind(
            "<KeyRelease>",
            lambda event: self.load_bills()
        )

        # PAYMENT STATUS FILTER

        self.status_filter = ctk.CTkOptionMenu(
            filters,
            values=[
                "All",
                "Pending",
                "Partial",
                "Paid"
            ],
            command=lambda value: self.load_bills()
        )

        self.status_filter.pack(
            side="left",
            padx=5
        )

        # BILLING TYPE FILTER

        self.type_filter = ctk.CTkOptionMenu(
            filters,
            values=["All", "OPD", "IPD"],
            command=lambda value: self.load_bills()
        )

        self.type_filter.pack(
            side="left",
            padx=5
        )

        ctk.CTkButton(
            filters,
            text="Reset Filters",
            width=110,
            command=self.reset_filters
        ).pack(
            side="left",
            padx=8
        )

        self.record_count = ctk.CTkLabel(
            parent,
            text="Matching Bills: 0",
            font=("Arial", 16, "bold")
        )

        self.record_count.pack(
            anchor="w",
            padx=15,
            pady=10
        )

        # ======================================
        # BILLING TABLE
        # ======================================

        table_frame = ctk.CTkFrame(parent)

        table_frame.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=5
        )

        columns = (
            "bill_id",
            "patient",
            "type",
            "date",
            "total",
            "paid",
            "balance",
            "status"
        )

        self.bill_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse"
        )

        headings = {
            "bill_id": "Bill ID",
            "patient": "Patient Name",
            "type": "Type",
            "date": "Bill Date",
            "total": "Total (₹)",
            "paid": "Paid (₹)",
            "balance": "Balance (₹)",
            "status": "Status"
        }

        widths = {
            "bill_id": 100,
            "patient": 170,
            "type": 65,
            "date": 100,
            "total": 100,
            "paid": 100,
            "balance": 100,
            "status": 90
        }

        for column in columns:

            self.bill_table.heading(
                column,
                text=headings[column]
            )

            self.bill_table.column(
                column,
                width=widths[column],
                minwidth=60,
                anchor="center"
            )

        # SCROLLBARS

        vertical = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.bill_table.yview
        )

        horizontal = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.bill_table.xview
        )

        self.bill_table.configure(
            yscrollcommand=vertical.set,
            xscrollcommand=horizontal.set
        )

        self.bill_table.grid(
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

        # PAYMENT STATUS COLORS

        self.bill_table.tag_configure(
            "Paid",
            foreground="#15803D"
        )

        self.bill_table.tag_configure(
            "Pending",
            foreground="#DC2626"
        )

        self.bill_table.tag_configure(
            "Partial",
            foreground="#D97706"
        )

        # ======================================
        # ACTION BUTTONS
        # ======================================

        buttons = ctk.CTkFrame(
            parent,
            fg_color="transparent"
        )
        buttons.pack(
            side="bottom",
            fill="x",
            padx=10,
            pady=12,
            before=table_frame
        )
        ctk.CTkButton(
            buttons,
            text="View Invoice",
            command=self.view_invoice
        ).pack(
            side="left",
            padx=5
        )

        ctk.CTkButton(
            buttons,
            text="Record Payment",
            fg_color="#16A34A",
            command=self.open_payment
        ).pack(
            side="left",
            padx=5
        )

        ctk.CTkButton(
            buttons,
            text="Payment History",
            command=self.open_bill_payment_history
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
    # LOAD BILLING RECORDS
    # ==========================================

    def load_bills(self):

        for item in self.bill_table.get_children():

            self.bill_table.delete(item)

        rows = get_all_bills(

            search=self.search_entry.get(),

            status=self.status_filter.get(),

            billing_type=self.type_filter.get()

        )

        for bill in rows:

            self.bill_table.insert(

                "",
                "end",

                iid=str(bill["bill_id"]),

                values=(

                    f"BILL-{bill['bill_id']:04d}",

                    bill["patient_name"],

                    bill["billing_type"],

                    bill["bill_date"],

                    f"{bill['total_amount']:,.2f}",

                    f"{bill['paid_amount']:,.2f}",

                    f"{bill['balance_amount']:,.2f}",

                    bill["payment_status"]

                ),

                tags=(bill["payment_status"],)

            )

        self.record_count.configure(
            text=f"Matching Bills: {len(rows)}"
        )

    # ==========================================
    # RESET FILTERS
    # ==========================================

    def reset_filters(self):

        self.search_entry.delete(0, "end")

        self.status_filter.set("All")

        self.type_filter.set("All")

        self.load_bills()

    # ==========================================
    # GET SELECTED BILL
    # ==========================================

    def get_selected_bill_id(self):

        selected = self.bill_table.selection()

        if not selected:

            messagebox.showwarning(
                "Select Bill",
                "Please select a bill first."
            )

            return None

        return int(selected[0])

    # ==========================================
    # PAYMENT MANAGEMENT
    # ==========================================

    def create_payment_tab(self):

        parent = self.tabs.tab("Payment Management")

        form = ctk.CTkScrollableFrame(parent)

        form.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

        ctk.CTkLabel(
            form,
            text="Record Additional Payment",
            font=("Arial", 24, "bold")
        ).pack(
            anchor="w",
            pady=10
        )

        ctk.CTkLabel(
            form,
            text="Select an outstanding bill"
        ).pack(
            anchor="w",
            pady=(10, 4)
        )

        self.payment_bills = {}

        self.payment_bill_menu = ctk.CTkOptionMenu(
            form,
            values=["Select Bill"],
            height=40,
            command=self.on_payment_bill_changed
        )

        self.payment_bill_menu.pack(
            fill="x",
            pady=5
        )

        self.payment_info = ctk.CTkLabel(
            form,
            text="No bill selected.",
            font=("Arial", 17, "bold"),
            justify="left"
        )

        self.payment_info.pack(
            anchor="w",
            pady=20
        )

        # PAYMENT AMOUNT

        ctk.CTkLabel(
            form,
            text="Payment Amount (₹)"
        ).pack(anchor="w")

        self.additional_amount = ctk.CTkEntry(
            form,
            height=40
        )

        self.additional_amount.pack(
            fill="x",
            pady=(5, 15)
        )

        # PAYMENT METHOD

        ctk.CTkLabel(
            form,
            text="Payment Method"
        ).pack(anchor="w")

        self.additional_method = ctk.CTkOptionMenu(
            form,
            values=[
                "Select Method",
                "Cash",
                "UPI",
                "Card",
                "Bank Transfer"
            ],
            height=40
        )

        self.additional_method.pack(
            fill="x",
            pady=5
        )

        ctk.CTkButton(
            form,
            text="Confirm Payment",
            fg_color="#16A34A",
            hover_color="#15803D",
            height=45,
            command=self.submit_payment
        ).pack(
            anchor="w",
            pady=20
        )

    # ==========================================
    # LOAD OUTSTANDING BILLS
    # ==========================================

    def load_payment_bills(self):

        self.payment_bills = {}

        for bill in get_all_bills():

            if bill["balance_amount"] <= 0:
                continue

            label = (
                f"BILL-{bill['bill_id']:04d}"
                f" | {bill['patient_name']}"
            )

            self.payment_bills[label] = bill

        self.payment_bill_menu.configure(
            values=["Select Bill"] +
            list(self.payment_bills.keys())
        )

        self.payment_bill_menu.set("Select Bill")

        self.payment_info.configure(
            text="No bill selected."
        )

        self.additional_amount.delete(0, "end")

        self.additional_method.set("Select Method")

        self.selected_bill_id = None

    # ==========================================
    # PAYMENT BILL SELECTED
    # AUTOMATIC PAYMENT AMOUNT
    # ==========================================

    def on_payment_bill_changed(self, value):

        bill = self.payment_bills.get(value)

        # Clear previous payment amount

        self.additional_amount.delete(0, "end")

        if not bill:

            self.selected_bill_id = None

            self.payment_info.configure(
                text="No bill selected."
            )

            return

        self.selected_bill_id = bill["bill_id"]

        self.payment_info.configure(

            text=(

                f"Patient: {bill['patient_name']}\n\n"

                f"Total: ₹{bill['total_amount']:,.2f}\n"

                f"Already Paid: ₹{bill['paid_amount']:,.2f}\n"

                f"Outstanding: ₹{bill['balance_amount']:,.2f}\n"

                f"Status: {bill['payment_status']}"

            )

        )

        # Automatically fill outstanding amount

        self.additional_amount.insert(
            0,
            f"{bill['balance_amount']:.2f}"
        )

    # ==========================================
    # OPEN PAYMENT FROM RECORDS
    # ==========================================

    def open_payment(self):

        bill_id = self.get_selected_bill_id()

        if bill_id is None:
            return

        self.load_payment_bills()

        for label, bill in self.payment_bills.items():

            if bill["bill_id"] == bill_id:

                self.payment_bill_menu.set(label)

                self.on_payment_bill_changed(label)

                self.tabs.set("Payment Management")

                return

        messagebox.showinfo(
            "Payment Information",
            "This bill has no outstanding balance."
        )

    # ==========================================
    # SUBMIT PAYMENT
    # ==========================================

    def submit_payment(self):

        if self.selected_bill_id is None:

            messagebox.showerror(
                "Validation Error",
                "Select an outstanding bill."
            )

            return

        amount = self.additional_amount.get()

        method = self.additional_method.get()

        if not messagebox.askyesno(
            "Confirm Payment",
            f"Record payment of ₹{amount}?"
        ):

            return

        success, message = record_payment(
            self.selected_bill_id,
            amount,
            method
        )

        if success:

            messagebox.showinfo(
                "Success",
                message
            )

            self.refresh_data()

            self.tabs.set("Billing Records")

        else:

            messagebox.showerror(
                "Payment Error",
                message
            )

    # ==========================================
    # VIEW INVOICE
    # PDF DOWNLOAD AND PRINTING
    # ==========================================

    def open_bill_payment_history(self):

        bill_id = self.get_selected_bill_id()

        if bill_id is None:
            return

        try:

            self.payment_history_frame.show_bill_history(
                bill_id
            )

        except Exception as error:

            messagebox.showerror(
                "Payment History Error",
                str(error)
            )


    def view_invoice(self):

        bill_id = self.get_selected_bill_id()

        if bill_id is None:
            return

        bill = get_bill(bill_id)

        if not bill:

            messagebox.showerror(
                "Error",
                "Bill not found."
            )

            return

        # ======================================
        # INVOICE WINDOW
        # ======================================

        window = ctk.CTkToplevel(self)

        window.title(
            f"Invoice BILL-{bill_id:04d}"
        )

        window.geometry("740x600+100+40")

        window.minsize(600, 450)

        window.transient(
            self.winfo_toplevel()
        )

        window.grab_set()

        # ======================================
        # INVOICE TEXT
        # ======================================

        text = ctk.CTkTextbox(
            window,
            font=("Consolas", 14)
        )

        text.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

        invoice = (

            "          HOSPITAL MANAGEMENT SYSTEM\n"

            "                 BILL INVOICE\n"

            "========================================\n\n"

            f"Bill ID: BILL-{bill_id:04d}\n"

            f"Date: {bill['bill_date']}\n"

            f"Patient: {bill['patient_name']}\n"

            f"Doctor: {bill['doctor_name'] or 'N/A'}\n"

            f"Billing Type: {bill['billing_type']}\n"

            f"Description: {bill['description']}\n\n"

            "----------------------------------------\n"

            f"Consultation: ₹{bill['consultation_charge']:,.2f}\n"

            f"Bed Days: {bill['bed_days']}\n"

            f"Bed Charges: ₹{bill['bed_charge']:,.2f}\n"

            f"Medicines: ₹{bill['medicine_charge']:,.2f}\n"

            f"Treatment: ₹{bill['treatment_charge']:,.2f}\n"

            f"Other Charges: ₹{bill['other_charge']:,.2f}\n"

            "----------------------------------------\n"

            f"Subtotal: ₹{bill['subtotal']:,.2f}\n"

            f"Discount: ₹{bill['discount_amount']:,.2f}\n"

            f"FINAL TOTAL: ₹{bill['total_amount']:,.2f}\n"

            f"PAID: ₹{bill['paid_amount']:,.2f}\n"

            f"BALANCE: ₹{bill['balance_amount']:,.2f}\n"

            f"Status: {bill['payment_status']}\n"

            f"Payment Method: {bill['payment_method'] or 'N/A'}\n"

            "========================================\n\n"

            "              Thank You!"

        )

        text.insert("1.0", invoice)

        text.configure(state="disabled")

        # ======================================
        # EXPORT INVOICE FUNCTION
        # ======================================

        def export_invoice(open_for_print=False):

            from tkinter import filedialog

            try:

                from services.invoice_service import (
                    generate_invoice_pdf,
                    get_invoice_filename,
                    open_invoice_pdf
                )

                output_path = filedialog.asksaveasfilename(

                    parent=window,

                    title=(
                        "Save Invoice for Printing"
                        if open_for_print
                        else "Save Hospital Invoice"
                    ),

                    initialfile=get_invoice_filename(
                        bill_id
                    ),

                    defaultextension=".pdf",

                    filetypes=[
                        ("PDF Documents", "*.pdf")
                    ],

                    confirmoverwrite=True

                )

                if not output_path:
                    return

                saved_path = generate_invoice_pdf(
                    bill_id,
                    output_path
                )

            except Exception as error:

                messagebox.showerror(
                    "Invoice Export Error",
                    str(error),
                    parent=window
                )

                return

            # ==================================
            # OPEN PDF FOR PRINTING
            # ==================================

            if open_for_print:

                try:

                    open_invoice_pdf(saved_path)

                except Exception as error:

                    messagebox.showerror(

                        "PDF Opening Error",

                        f"Invoice saved at:\n"
                        f"{saved_path}\n\n"
                        f"{error}",

                        parent=window

                    )

            # ==================================
            # DOWNLOAD SUCCESS MESSAGE
            # ==================================

            else:

                messagebox.showinfo(

                    "PDF Download Successful",

                    "Invoice saved successfully.\n\n"

                    f"Location:\n{saved_path}",

                    parent=window

                )

        # ======================================
        # INVOICE ACTION BUTTONS
        # ======================================

        buttons = ctk.CTkFrame(
            window,
            fg_color="transparent"
        )

        buttons.pack(
            side="bottom",
            fill="x",
            padx=15,
            pady=(5, 15),
            before=text
        )
        for column in range(3):

            buttons.grid_columnconfigure(
                column,
                weight=1
            )

        # DOWNLOAD PDF BUTTON

        ctk.CTkButton(

            buttons,

            text="Download PDF",

            height=40,

            fg_color="#16A34A",

            hover_color="#15803D",

            command=export_invoice

        ).grid(

            row=0,

            column=0,

            sticky="ew",

            padx=4

        )

        # OPEN / PRINT INVOICE BUTTON

        ctk.CTkButton(

            buttons,

            text="Open / Print Invoice",

            height=40,

            command=lambda: export_invoice(
                open_for_print=True
            )

        ).grid(

            row=0,

            column=1,

            sticky="ew",

            padx=4

        )

        # CLOSE INVOICE BUTTON

        ctk.CTkButton(

            buttons,

            text="Close Invoice",

            height=40,

            fg_color="#64748B",

            hover_color="#475569",

            command=window.destroy

        ).grid(

            row=0,

            column=2,

            sticky="ew",

            padx=4

        )

    # ==========================================
    # REFRESH STATISTICS
    # ==========================================

    def refresh_statistics(self):

        stats = get_billing_statistics()

        self.stat_labels[
            "Total Bills"
        ].configure(
            text=str(stats["total_bills"])
        )

        self.stat_labels[
            "Total Collected"
        ].configure(
            text=f"₹{stats['total_collected']:,.2f}"
        )

        self.stat_labels[
            "Outstanding Amount"
        ].configure(
            text=f"₹{stats['total_pending']:,.2f}"
        )

        unsettled = (

            stats["pending_bills"]

            + stats["partial_bills"]

        )

        self.stat_labels[
            "Unsettled Bills"
        ].configure(
            text=str(unsettled)
        )

    # ==========================================
    # REFRESH ALL DATA
    # ==========================================

    def refresh_data(self):

        self.refresh_statistics()

        self.load_bills()

        self.load_payment_bills()

        if hasattr(self, "payment_history_frame"):

            self.payment_history_frame.refresh_data()