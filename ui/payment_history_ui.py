import customtkinter as ctk

from tkinter import ttk, messagebox
from datetime import date

from services.billing_service import (
    get_payment_history,
    get_payment_summary,
    get_bill_payment_history,
    get_bill_payment_summary,
    get_bill
)


# ==========================================
# PAYMENT HISTORY MANAGEMENT
# ==========================================

class PaymentHistoryFrame(ctk.CTkScrollableFrame):

    def __init__(self, master):

        super().__init__(
            master,
            fg_color="transparent"
        )

        self.stat_labels = {}

        self.create_header()

        self.create_statistics()

        self.create_filters()

        self.create_transaction_table()

        self.create_action_buttons()

        self.refresh_data()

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
            padx=12,
            pady=(8, 12)
        )

        ctk.CTkLabel(

            header,

            text="Payment Transaction History",

            font=("Arial", 24, "bold")

        ).pack(
            anchor="w"
        )

        ctk.CTkLabel(

            header,

            text=(
                "Track individual payments, payment methods "
                "and previous collected balances."
            ),

            font=("Arial", 13),

            text_color=(
                "#475569",
                "#94A3B8"
            )

        ).pack(

            anchor="w",

            pady=(4, 0)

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

            padx=10,

            pady=(0, 12)

        )

        cards = [

            (
                "Total Transactions",
                "#2563EB"
            ),

            (
                "Recorded Payments",
                "#16A34A"
            ),

            (
                "Opening Paid Balance",
                "#D97706"
            ),

            (
                "Total Collected",
                "#7C3AED"
            )

        ]

        for index, (title, color) in enumerate(cards):

            container.grid_columnconfigure(

                index,

                weight=1,

                uniform="payment_cards"

            )

            card = ctk.CTkFrame(

                container,

                fg_color=color,

                corner_radius=10

            )

            card.grid(

                row=0,

                column=index,

                sticky="ew",

                padx=4

            )

            ctk.CTkLabel(

                card,

                text=title,

                font=("Arial", 13, "bold"),

                text_color="white"

            ).pack(

                pady=(12, 4)

            )

            value = ctk.CTkLabel(

                card,

                text="0",

                font=("Arial", 23, "bold"),

                text_color="white"

            )

            value.pack(

                pady=(0, 12)

            )

            self.stat_labels[title] = value

        # ======================================
        # OPENING BALANCE EXPLANATION
        # ======================================

        self.history_notice = ctk.CTkLabel(

            self,

            text="",

            font=("Arial", 12),

            text_color=(
                "#475569",
                "#94A3B8"
            ),

            wraplength=1000,

            justify="left"

        )

        self.history_notice.pack(

            anchor="w",

            padx=15,

            pady=(0, 8)

        )

    # ==========================================
    # SEARCH AND FILTERS
    # ==========================================

    def create_filters(self):

        filters = ctk.CTkFrame(

            self,

            corner_radius=10

        )

        filters.pack(

            fill="x",

            padx=10,

            pady=5

        )

        for column in range(4):

            filters.grid_columnconfigure(

                column,

                weight=1

            )

        # ======================================
        # SEARCH FIELD
        # ======================================

        ctk.CTkLabel(

            filters,

            text="Search Transactions"

        ).grid(

            row=0,

            column=0,

            columnspan=2,

            sticky="w",

            padx=10,

            pady=(8, 2)

        )

        self.search_entry = ctk.CTkEntry(

            filters,

            height=34,

            placeholder_text=(
                "Patient name, Bill ID or Transaction ID"
            )

        )

        self.search_entry.grid(

            row=1,

            column=0,

            columnspan=2,

            sticky="ew",

            padx=10,

            pady=(0, 8)

        )

        self.search_entry.bind(

            "<KeyRelease>",

            lambda event: self.load_transactions()

        )

        # ======================================
        # PAYMENT METHOD FILTER
        # ======================================

        ctk.CTkLabel(

            filters,

            text="Payment Method"

        ).grid(

            row=0,

            column=2,

            sticky="w",

            padx=8,

            pady=(8, 2)

        )

        self.method_filter = ctk.CTkOptionMenu(

            filters,

            values=[

                "All",

                "Cash",

                "UPI",

                "Card",

                "Bank Transfer"

            ],

            command=lambda value:
                self.load_transactions()

        )

        self.method_filter.grid(

            row=1,

            column=2,

            sticky="ew",

            padx=8,

            pady=(0, 8)

        )

        self.method_filter.set("All")

        # ======================================
        # TRANSACTION TYPE FILTER
        # ======================================

        ctk.CTkLabel(

            filters,

            text="Transaction Type"

        ).grid(

            row=0,

            column=3,

            sticky="w",

            padx=8,

            pady=(8, 2)

        )

        self.type_filter = ctk.CTkOptionMenu(

            filters,

            values=[

                "All",

                "Initial Payment",

                "Additional Payment"

            ],

            command=lambda value:
                self.load_transactions()

        )

        self.type_filter.grid(

            row=1,

            column=3,

            sticky="ew",

            padx=8,

            pady=(0, 8)

        )

        self.type_filter.set("All")

        # ======================================
        # START DATE
        # ======================================

        ctk.CTkLabel(

            filters,

            text="From Date (YYYY-MM-DD)"

        ).grid(

            row=2,

            column=0,

            sticky="w",

            padx=10,

            pady=(2, 2)

        )

        self.start_date_entry = ctk.CTkEntry(

            filters,

            height=34,

            placeholder_text="YYYY-MM-DD"

        )

        self.start_date_entry.grid(

            row=3,

            column=0,

            sticky="ew",

            padx=10,

            pady=(0, 10)

        )

        # ======================================
        # END DATE
        # ======================================

        ctk.CTkLabel(

            filters,

            text="To Date (YYYY-MM-DD)"

        ).grid(

            row=2,

            column=1,

            sticky="w",

            padx=10,

            pady=(2, 2)

        )

        self.end_date_entry = ctk.CTkEntry(

            filters,

            height=34,

            placeholder_text="YYYY-MM-DD"

        )

        self.end_date_entry.grid(

            row=3,

            column=1,

            sticky="ew",

            padx=10,

            pady=(0, 10)

        )

        # ======================================
        # APPLY FILTERS
        # ======================================

        ctk.CTkButton(

            filters,

            text="Apply Filters",

            height=34,

            command=lambda:
                self.load_transactions(
                    show_error=True
                )

        ).grid(

            row=3,

            column=2,

            sticky="ew",

            padx=8,

            pady=(0, 10)

        )

        # ======================================
        # RESET FILTERS
        # ======================================

        ctk.CTkButton(

            filters,

            text="Reset Filters",

            height=34,

            fg_color="#64748B",

            hover_color="#475569",

            command=self.reset_filters

        ).grid(

            row=3,

            column=3,

            sticky="ew",

            padx=8,

            pady=(0, 10)

        )

        # ======================================
        # FILTER ERROR MESSAGE
        # ======================================

        self.filter_error = ctk.CTkLabel(

            self,

            text="",

            wraplength=900,

            text_color=(
                "#B91C1C",
                "#FCA5A5"
            )

        )

        # Error label will only be displayed
        # when an actual filter error occurs.

        # ======================================
        # MATCHING RECORDS
        # ======================================

        self.record_count = ctk.CTkLabel(

            self,

            text="Matching Transactions: 0",

            font=("Arial", 15, "bold")

        )

        self.record_count.pack(

            anchor="w",

            padx=15,

            pady=(10, 5)

        )

    # ==========================================
    # DISPLAY FILTER ERROR
    # ==========================================

    def show_filter_error(self, message):

        self.filter_error.configure(
            text=message
        )

        self.filter_error.pack(

            anchor="w",

            padx=15,

            pady=5,

            before=self.record_count

        )

    # ==========================================
    # HIDE FILTER ERROR
    # ==========================================

    def hide_filter_error(self):

        self.filter_error.configure(
            text=""
        )

        self.filter_error.pack_forget()

    # ==========================================
    # TRANSACTION TABLE
    # ==========================================

    def create_transaction_table(self):

        self.table_frame = ctk.CTkFrame(

            self,

            corner_radius=8

        )

        # IMPORTANT:
        # The complete page is scrollable.
        # The table must keep its natural height.

        self.table_frame.pack(

            fill="x",

            padx=10,

            pady=5

        )

        columns = (

            "transaction_id",

            "bill_id",

            "patient",

            "amount",

            "method",

            "type",

            "payment_date"

        )

        self.transaction_table = ttk.Treeview(

            self.table_frame,

            columns=columns,

            show="headings",

            selectmode="browse",

            height=7

        )

        headings = {

            "transaction_id": "Transaction ID",

            "bill_id": "Bill ID",

            "patient": "Patient Name",

            "amount": "Amount (₹)",

            "method": "Payment Method",

            "type": "Transaction Type",

            "payment_date": "Payment Date & Time"

        }

        widths = {

            "transaction_id": 110,

            "bill_id": 100,

            "patient": 180,

            "amount": 110,

            "method": 120,

            "type": 150,

            "payment_date": 180

        }

        for column in columns:

            self.transaction_table.heading(

                column,

                text=headings[column]

            )

            self.transaction_table.column(

                column,

                width=widths[column],

                minwidth=70,

                anchor="center"

            )

        # ======================================
        # VERTICAL SCROLLBAR
        # ======================================

        vertical_scrollbar = ttk.Scrollbar(

            self.table_frame,

            orient="vertical",

            command=self.transaction_table.yview

        )

        # ======================================
        # HORIZONTAL SCROLLBAR
        # ======================================

        horizontal_scrollbar = ttk.Scrollbar(

            self.table_frame,

            orient="horizontal",

            command=self.transaction_table.xview

        )

        self.transaction_table.configure(

            yscrollcommand=vertical_scrollbar.set,

            xscrollcommand=horizontal_scrollbar.set

        )

        # ======================================
        # TABLE POSITION
        # ======================================

        self.transaction_table.grid(

            row=0,

            column=0,

            sticky="nsew"

        )

        vertical_scrollbar.grid(

            row=0,

            column=1,

            sticky="ns"

        )

        horizontal_scrollbar.grid(

            row=1,

            column=0,

            sticky="ew"

        )

        self.table_frame.grid_columnconfigure(

            0,

            weight=1

        )

        self.table_frame.grid_rowconfigure(

            0,

            weight=1

        )

        self.transaction_table.bind(

            "<Double-1>",

            lambda event:
                self.view_transaction_details()

        )

        # ======================================
        # EMPTY TABLE INFORMATION
        # ======================================

        self.empty_notice = ctk.CTkLabel(

            self,

            text="",

            font=("Arial", 12),

            text_color=(
                "#64748B",
                "#94A3B8"
            )

        )

        self.empty_notice.pack(

            anchor="w",

            padx=15,

            pady=(3, 5)

        )

    # ==========================================
    # ACTION BUTTONS
    # ==========================================

    def create_action_buttons(self):

        buttons = ctk.CTkFrame(

            self,

            fg_color="transparent"

        )

        # IMPORTANT:
        # Buttons are placed after the table.
        # Page scrolling keeps them accessible.

        buttons.pack(

            fill="x",

            padx=10,

            pady=(10, 15)

        )

        # ======================================
        # VIEW TRANSACTION
        # ======================================

        ctk.CTkButton(

            buttons,

            text="View Transaction",

            height=36,

            command=self.view_transaction_details

        ).pack(

            side="left",

            padx=4

        )

        # ======================================
        # VIEW BILL HISTORY
        # ======================================

        ctk.CTkButton(

            buttons,

            text="View Bill History",

            height=36,

            fg_color="#16A34A",

            hover_color="#15803D",

            command=self.view_bill_history

        ).pack(

            side="left",

            padx=4

        )

        # ======================================
        # TODAY'S PAYMENTS
        # ======================================

        ctk.CTkButton(

            buttons,

            text="Today's Payments",

            height=36,

            command=self.show_today_payments

        ).pack(

            side="left",

            padx=4

        )

        # ======================================
        # REFRESH
        # ======================================

        ctk.CTkButton(

            buttons,

            text="Refresh",

            height=36,

            command=self.refresh_data

        ).pack(

            side="left",

            padx=4

        )

    # ==========================================
    # REFRESH STATISTICS
    # ==========================================

    def refresh_statistics(self):

        summary = get_payment_summary()

        self.stat_labels[
            "Total Transactions"
        ].configure(

            text=str(
                summary["total_transactions"]
            )

        )

        self.stat_labels[
            "Recorded Payments"
        ].configure(

            text=(
                f"₹{summary['recorded_payments']:,.2f}"
            )

        )

        self.stat_labels[
            "Opening Paid Balance"
        ].configure(

            text=(
                f"₹{summary['opening_paid_balance']:,.2f}"
            )

        )

        self.stat_labels[
            "Total Collected"
        ].configure(

            text=(
                f"₹{summary['total_collected']:,.2f}"
            )

        )

        # ======================================
        # CONSISTENCY WARNING
        # ======================================

        if not summary["history_consistent"]:

            self.history_notice.configure(

                text=(

                    "Warning: Payment history consistency "

                    "check failed."

                ),

                text_color=(
                    "#B91C1C",
                    "#FCA5A5"
                )

            )

        # ======================================
        # OPENING PAID BALANCE NOTICE
        # ======================================

        elif summary["opening_paid_balance"] > 0:

            self.history_notice.configure(

                text=(

                    "Opening Paid Balance represents payments "

                    "collected before individual transaction "

                    "tracking was introduced. Their original "

                    "transaction details are unavailable."

                ),

                text_color=(
                    "#475569",
                    "#94A3B8"
                )

            )

        # ======================================
        # CONSISTENT HISTORY
        # ======================================

        else:

            self.history_notice.configure(

                text=(

                    "Payment history is consistent with "

                    "the recorded billing totals."

                ),

                text_color=(
                    "#15803D",
                    "#86EFAC"
                )

            )

    # ==========================================
    # LOAD TRANSACTIONS
    # ==========================================

    def load_transactions(
        self,
        show_error=False
    ):

        try:

            start_date = (

                self.start_date_entry.get().strip()

                or None

            )

            end_date = (

                self.end_date_entry.get().strip()

                or None

            )

            rows = get_payment_history(

                search=self.search_entry.get(),

                payment_method=self.method_filter.get(),

                transaction_type=self.type_filter.get(),

                start_date=start_date,

                end_date=end_date

            )

        except ValueError as error:

            self.show_filter_error(
                str(error)
            )

            if show_error:

                messagebox.showerror(

                    "Filter Error",

                    str(error)

                )

            return

        except Exception as error:

            self.show_filter_error(

                f"Unable to load transactions: {error}"

            )

            if show_error:

                messagebox.showerror(

                    "Payment History Error",

                    str(error)

                )

            return

        self.hide_filter_error()

        # ======================================
        # CLEAR EXISTING TABLE
        # ======================================

        for item in self.transaction_table.get_children():

            self.transaction_table.delete(item)

        matching_total = 0

        # ======================================
        # INSERT TRANSACTIONS
        # ======================================

        for transaction in rows:

            matching_total += transaction["amount"]

            self.transaction_table.insert(

                "",

                "end",

                iid=str(
                    transaction["transaction_id"]
                ),

                values=(

                    f"TXN-{transaction['transaction_id']:04d}",

                    f"BILL-{transaction['bill_id']:04d}",

                    transaction["patient_name"],

                    f"{transaction['amount']:,.2f}",

                    transaction["payment_method"],

                    transaction["transaction_type"],

                    transaction["payment_date"]

                )

            )

        # ======================================
        # UPDATE MATCHING TOTAL
        # ======================================

        self.record_count.configure(

            text=(

                f"Matching Transactions: {len(rows)}"

                f"    |    "

                f"Matching Amount: ₹{matching_total:,.2f}"

            )

        )

        # ======================================
        # EMPTY TRANSACTION HANDLING
        # ======================================

        if not rows:

            self.empty_notice.configure(

                text=(

                    "No matching payment transactions found. "

                    "New payments will appear here automatically "

                    "when they match the selected filters."

                )

            )

        else:

            self.empty_notice.configure(
                text=""
            )

    # ==========================================
    # RESET FILTERS
    # ==========================================

    def reset_filters(self):

        self.search_entry.delete(

            0,

            "end"

        )

        self.start_date_entry.delete(

            0,

            "end"

        )

        self.end_date_entry.delete(

            0,

            "end"

        )

        self.method_filter.set(
            "All"
        )

        self.type_filter.set(
            "All"
        )

        self.hide_filter_error()

        self.refresh_data()

    # ==========================================
    # SHOW TODAY'S PAYMENTS
    # ==========================================

    def show_today_payments(self):

        today = date.today().isoformat()

        self.start_date_entry.delete(

            0,

            "end"

        )

        self.end_date_entry.delete(

            0,

            "end"

        )

        self.start_date_entry.insert(

            0,

            today

        )

        self.end_date_entry.insert(

            0,

            today

        )

        self.load_transactions(

            show_error=True

        )

    # ==========================================
    # GET SELECTED TRANSACTION
    # ==========================================

    def get_selected_transaction(self):

        selected = self.transaction_table.selection()

        if not selected:

            messagebox.showwarning(

                "Select Transaction",

                "Please select a payment transaction first."

            )

            return None

        transaction_id = int(

            selected[0]

        )

        rows = get_payment_history()

        for transaction in rows:

            if transaction["transaction_id"] == transaction_id:

                return transaction

        messagebox.showerror(

            "Transaction Error",

            "Selected transaction was not found."

        )

        return None

    # ==========================================
    # CREATE DETAIL WINDOW
    # ==========================================

    def create_detail_window(
        self,
        title,
        content
    ):

        window = ctk.CTkToplevel(

            self

        )

        window.title(title)

        # Compact window size to prevent
        # buttons from hiding behind taskbar.

        window.geometry(

            "680x540+120+40"

        )

        window.minsize(

            500,

            350

        )

        window.transient(

            self.winfo_toplevel()

        )

        # ======================================
        # FIXED BOTTOM CLOSE BUTTON
        # ======================================

        ctk.CTkButton(

            window,

            text="Close",

            height=38,

            command=window.destroy

        ).pack(

            side="bottom",

            pady=12

        )

        # ======================================
        # SCROLLABLE DETAILS
        # ======================================

        textbox = ctk.CTkTextbox(

            window,

            font=("Consolas", 14),

            wrap="word"

        )

        textbox.pack(

            fill="both",

            expand=True,

            padx=15,

            pady=15

        )

        textbox.insert(

            "1.0",

            content

        )

        textbox.configure(

            state="disabled"

        )

        window.grab_set()

    # ==========================================
    # VIEW TRANSACTION DETAILS
    # ==========================================

    def view_transaction_details(self):

        try:

            transaction = self.get_selected_transaction()

            if transaction is None:

                return

            content = (

                "PAYMENT TRANSACTION DETAILS\n"

                "====================================\n\n"

                f"Transaction ID: "

                f"TXN-{transaction['transaction_id']:04d}\n\n"

                f"Bill ID: "

                f"BILL-{transaction['bill_id']:04d}\n"

                f"Patient: {transaction['patient_name']}\n\n"

                f"Payment Amount: "

                f"₹{transaction['amount']:,.2f}\n"

                f"Payment Method: "

                f"{transaction['payment_method']}\n"

                f"Transaction Type: "

                f"{transaction['transaction_type']}\n"

                f"Payment Date: "

                f"{transaction['payment_date']}\n\n"

                "------------------------------------\n"

                "CURRENT BILL SUMMARY\n"

                "------------------------------------\n\n"

                f"Total Bill: "

                f"₹{transaction['total_amount']:,.2f}\n"

                f"Total Paid: "

                f"₹{transaction['paid_amount']:,.2f}\n"

                f"Outstanding: "

                f"₹{transaction['balance_amount']:,.2f}\n"

                f"Payment Status: "

                f"{transaction['payment_status']}\n\n"

                f"Notes: {transaction['notes'] or 'N/A'}\n"

                "\n===================================="

            )

            self.create_detail_window(

                "Payment Transaction",

                content

            )

        except Exception as error:

            messagebox.showerror(

                "Transaction Error",

                str(error)

            )

    # ==========================================
    # VIEW COMPLETE BILL PAYMENT HISTORY
    # ==========================================

    def view_bill_history(self):

        try:

            transaction = self.get_selected_transaction()

            if transaction is None:

                return

            self.show_bill_history(

                transaction["bill_id"]

            )

        except Exception as error:

            messagebox.showerror(

                "Payment History Error",

                str(error)

            )

    # ==========================================
    # DISPLAY PARTICULAR BILL HISTORY
    # ==========================================

    def show_bill_history(self, bill_id):

        bill = get_bill(bill_id)

        summary = get_bill_payment_summary(

            bill_id

        )

        history = get_bill_payment_history(

            bill_id

        )

        if not bill or not summary:

            messagebox.showerror(

                "Bill Error",

                "Bill record was not found."

            )

            return

        lines = [

            "COMPLETE BILL PAYMENT HISTORY",

            "====================================",

            "",

            f"Bill ID: BILL-{bill_id:04d}",

            f"Patient: {bill['patient_name']}",

            "",

            f"Total Bill: ₹{summary['total_amount']:,.2f}",

            f"Opening Paid Balance: "

            f"₹{summary['opening_paid_balance']:,.2f}",

            f"Recorded Payments: "

            f"₹{summary['recorded_payments']:,.2f}",

            f"Total Paid: ₹{summary['paid_amount']:,.2f}",

            f"Outstanding: "

            f"₹{summary['balance_amount']:,.2f}",

            f"Status: {summary['payment_status']}",

            f"Transactions: {summary['transaction_count']}",

            "",

            "------------------------------------",

            "RECORDED PAYMENT TRANSACTIONS",

            "------------------------------------",

            ""

        ]

        # ======================================
        # CONSISTENCY WARNING
        # ======================================

        if not summary["history_consistent"]:

            lines.append(

                "WARNING: Payment history consistency "

                "check failed."

            )

            lines.append("")

        # ======================================
        # EMPTY HISTORY
        # ======================================

        if not history:

            lines.append(

                "No individual payment transactions "

                "have been recorded."

            )

        # ======================================
        # TRANSACTION DETAILS
        # ======================================

        for payment in history:

            lines.extend([

                f"TXN-{payment['transaction_id']:04d}",

                f"Amount: ₹{payment['amount']:,.2f}",

                f"Method: {payment['payment_method']}",

                f"Type: {payment['transaction_type']}",

                f"Date: {payment['payment_date']}",

                f"Notes: {payment['notes'] or 'N/A'}",

                "------------------------------------",

                ""

            ])

        # ======================================
        # OPENING BALANCE INFORMATION
        # ======================================

        if summary["opening_paid_balance"] > 0:

            lines.extend([

                "",

                "Note: Opening paid balance contains "

                "previous payments for which individual "

                "transaction details are unavailable."

            ])

        self.create_detail_window(

            f"Payment History BILL-{bill_id:04d}",

            "\n".join(lines)

        )

    # ==========================================
    # REFRESH COMPLETE PAYMENT HISTORY
    # ==========================================

    def refresh_data(self):

        try:

            self.refresh_statistics()

            self.load_transactions(

                show_error=True

            )

        except Exception as error:

            messagebox.showerror(

                "Payment History Error",

                str(error)

            )