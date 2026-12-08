import customtkinter as ctk

from tkinter import ttk, messagebox
from copy import deepcopy

from config import (
    APP_NAME,
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    MIN_WINDOW_WIDTH,
    MIN_WINDOW_HEIGHT,
    DEFAULT_APPEARANCE,
    DEFAULT_THEME
)

from database import initialize_database

from billing_migration import migrate_billing_database

from services.settings_service import (
    get_settings,
    get_theme_colors,
    save_appearance_mode
)

from ui.dashboard_ui import DashboardFrame
from ui.patient_ui import PatientManagementFrame
from ui.doctor_ui import DoctorManagementFrame
from ui.appointment_ui import AppointmentManagementFrame
from ui.admission_ui import AdmissionManagementFrame
from ui.billing_ui import BillingManagementFrame
from ui.medical_record_ui import MedicalRecordManagementFrame
from ui.calendar_ui import CalendarManagementFrame
from ui.settings_ui import SettingsManagementFrame


# ==========================================
# MAIN APPLICATION
# ==========================================

class HospitalManagementApp(ctk.CTk):

    def __init__(self):

        super().__init__()

        # ======================================
        # LOAD SAVED APPLICATION SETTINGS
        # ======================================

        self.preferences = get_settings()

        self.current_appearance = self.preferences.get(
            "appearance_mode",
            DEFAULT_APPEARANCE
        )

        self.current_theme = self.preferences.get(
            "color_theme",
            DEFAULT_THEME
        )

        self.theme_colors = get_theme_colors(
            self.current_theme
        )

        # ======================================
        # APPLY SAVED APPEARANCE
        # ======================================

        ctk.set_appearance_mode(
            self.current_appearance
        )

        self.configure_color_theme()

        # ======================================
        # APPLICATION WINDOW
        # ======================================

        self.title(APP_NAME)

        self.geometry(
            f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}"
        )

        self.minsize(
            MIN_WINDOW_WIDTH,
            MIN_WINDOW_HEIGHT
        )

        self.grid_columnconfigure(
            1,
            weight=1
        )

        self.grid_rowconfigure(
            0,
            weight=1
        )

        # ======================================
        # APPLICATION STATE
        # ======================================

        self.navigation_buttons = {}

        self.current_page = None

        self.current_page_name = "Dashboard"

        # ======================================
        # CREATE APPLICATION COMPONENTS
        # ======================================

        self.create_sidebar()

        self.create_main_content()

        self.configure_table_style()

        self.show_page("Dashboard")

        # ======================================
        # SYSTEM APPEARANCE MONITORING
        # ======================================

        self.last_resolved_appearance = (
            ctk.get_appearance_mode()
        )

        self.after(
            750,
            self.monitor_system_appearance
        )

    # ==========================================
    # CONFIGURE CUSTOM COLOR THEME
    # ==========================================

    def configure_color_theme(self):

        ctk.set_default_color_theme(
            self.theme_colors["ctk_theme"]
        )

        theme = deepcopy(
            ctk.ThemeManager.theme
        )

        primary = self.theme_colors["primary"]

        hover = self.theme_colors["hover"]

        accent = self.theme_colors["accent"]

        # ======================================
        # BUTTON COLORS
        # ======================================

        theme["CTkButton"]["fg_color"] = [
            primary,
            primary
        ]

        theme["CTkButton"]["hover_color"] = [
            hover,
            hover
        ]

        # ======================================
        # DROPDOWN COLORS
        # ======================================

        theme["CTkOptionMenu"]["fg_color"] = [
            primary,
            primary
        ]

        theme["CTkOptionMenu"]["button_color"] = [
            hover,
            hover
        ]

        theme["CTkOptionMenu"]["button_hover_color"] = [
            primary,
            primary
        ]

        # ======================================
        # SEGMENTED BUTTON COLORS
        # ======================================

        theme["CTkSegmentedButton"]["selected_color"] = [
            primary,
            primary
        ]

        theme["CTkSegmentedButton"]["selected_hover_color"] = [
            hover,
            hover
        ]

        # ======================================
        # CHECKBOX COLORS
        # ======================================

        theme["CTkCheckBox"]["fg_color"] = [
            primary,
            primary
        ]

        theme["CTkCheckBox"]["hover_color"] = [
            hover,
            hover
        ]

        # ======================================
        # SWITCH COLORS
        # ======================================

        theme["CTkSwitch"]["progress_color"] = [
            primary,
            primary
        ]

        # ======================================
        # PROGRESS BAR COLORS
        # ======================================

        theme["CTkProgressBar"]["progress_color"] = [
            primary,
            accent
        ]

        # ======================================
        # SLIDER COLORS
        # ======================================

        theme["CTkSlider"]["progress_color"] = [
            primary,
            primary
        ]

        theme["CTkSlider"]["button_color"] = [
            primary,
            primary
        ]

        theme["CTkSlider"]["button_hover_color"] = [
            hover,
            hover
        ]

        # ======================================
        # APPLY UPDATED THEME
        # ======================================

        ctk.ThemeManager.theme = theme

    # ==========================================
    # TABLE STYLING
    # ==========================================

    def configure_table_style(self):

        style = ttk.Style(self)

        style.theme_use("clam")

        dark_mode = (
            ctk.get_appearance_mode() == "Dark"
        )

        primary = self.theme_colors["primary"]

        # ======================================
        # DARK MODE TABLE COLORS
        # ======================================

        if dark_mode:

            background = "#1E293B"

            foreground = "#F8FAFC"

            heading_background = "#334155"

            border_color = "#475569"

        # ======================================
        # LIGHT MODE TABLE COLORS
        # ======================================

        else:

            background = "#FFFFFF"

            foreground = "#0F172A"

            heading_background = "#E2E8F0"

            border_color = "#CBD5E1"

        # ======================================
        # TREEVIEW TABLE BODY
        # ======================================

        style.configure(

            "Treeview",

            background=background,

            foreground=foreground,

            fieldbackground=background,

            bordercolor=border_color,

            rowheight=32,

            font=("Arial", 11)

        )

        # ======================================
        # TREEVIEW TABLE HEADINGS
        # ======================================

        style.configure(

            "Treeview.Heading",

            background=heading_background,

            foreground=foreground,

            font=("Arial", 11, "bold"),

            relief="flat",

            padding=8

        )

        # ======================================
        # SELECTED TABLE ROW
        # ======================================

        style.map(

            "Treeview",

            background=[
                ("selected", primary)
            ],

            foreground=[
                ("selected", "#FFFFFF")
            ]

        )

        # ======================================
        # ACTIVE TABLE HEADINGS
        # ======================================

        style.map(

            "Treeview.Heading",

            background=[
                ("active", primary)
            ],

            foreground=[
                ("active", "#FFFFFF")
            ]

        )

        # ======================================
        # SCROLLBAR STYLING
        # ======================================

        for scrollbar in (

            "Vertical.TScrollbar",

            "Horizontal.TScrollbar"

        ):

            style.configure(

                scrollbar,

                background=heading_background,

                troughcolor=background,

                bordercolor=border_color,

                arrowcolor=foreground

            )

    # ==========================================
    # UPDATE TABLE STATUS COLORS
    # ==========================================

    def update_table_status_colors(self, parent):

        dark_mode = (
            ctk.get_appearance_mode() == "Dark"
        )

        # ======================================
        # DARK MODE STATUS COLORS
        # ======================================

        if dark_mode:

            green = "#86EFAC"

            red = "#FCA5A5"

            orange = "#FCD34D"

            blue = "#93C5FD"

        # ======================================
        # LIGHT MODE STATUS COLORS
        # ======================================

        else:

            green = "#15803D"

            red = "#B91C1C"

            orange = "#B45309"

            blue = "#1D4ED8"

        # ======================================
        # STATUS COLOR MAPPING
        # ======================================

        tag_colors = {

            "Paid": green,

            "Pending": red,

            "Partial": orange,

            "Available": green,

            "Occupied": orange,

            "Maintenance": red,

            "Admitted": blue,

            "Discharged": green,

            "Scheduled": blue,

            "Completed": green,

            "Cancelled": red,

            "Appointment": blue,

            "Admission": orange,

            "Discharge": green,

            "Unavailable": red

        }

        # ======================================
        # FIND TREEVIEW TABLES
        # ======================================

        for child in parent.winfo_children():

            if isinstance(child, ttk.Treeview):

                existing_tags = child.tk.call(

                    child._w,

                    "tag",

                    "names"

                )

                if isinstance(existing_tags, str):

                    existing_tags = child.tk.splitlist(
                        existing_tags
                    )

                for tag, color in tag_colors.items():

                    if tag in existing_tags:

                        child.tag_configure(

                            tag,

                            foreground=color

                        )

            self.update_table_status_colors(
                child
            )

    # ==========================================
    # SIDEBAR
    # ==========================================

    def create_sidebar(self):

        self.sidebar = ctk.CTkFrame(

            self,

            width=230,

            corner_radius=0,

            fg_color=self.theme_colors["sidebar"]

        )

        self.sidebar.grid(

            row=0,

            column=0,

            sticky="nsew"

        )

        self.sidebar.grid_propagate(False)

        self.sidebar.grid_columnconfigure(

            0,

            weight=1

        )

        # ======================================
        # APPLICATION BRANDING
        # ======================================

        ctk.CTkLabel(

            self.sidebar,

            text="HOSPITAL",

            font=("Arial", 26, "bold"),

            text_color="#FFFFFF"

        ).pack(

            pady=(30, 0)

        )

        ctk.CTkLabel(

            self.sidebar,

            text="Management System",

            font=("Arial", 13),

            text_color="#CBD5E1"

        ).pack(

            pady=(0, 35)

        )

        # ======================================
        # NAVIGATION MENU
        # ======================================

        menu_items = [

            "Dashboard",

            "Patients",

            "Doctors",

            "Appointments",

            "Admission & Discharge",

            "Billing",

            "Medical Records",

            "Calendar",

            "Settings"

        ]

        # ======================================
        # CREATE NAVIGATION BUTTONS
        # ======================================

        for item in menu_items:

            button = ctk.CTkButton(

                self.sidebar,

                text=item,

                height=45,

                corner_radius=8,

                anchor="w",

                font=("Arial", 14),

                fg_color="transparent",

                hover_color=self.theme_colors["hover"],

                text_color="#FFFFFF",

                command=lambda page=item:
                    self.show_page(page)

            )

            button.pack(

                fill="x",

                padx=15,

                pady=4

            )

            self.navigation_buttons[item] = button

        # ======================================
        # SIDEBAR FOOTER
        # ======================================

        ctk.CTkLabel(

            self.sidebar,

            text=(

                "BBAT104 - TQM\n"

                "Academic Project 2026-27"

            ),

            font=("Arial", 12),

            text_color="#CBD5E1"

        ).pack(

            side="bottom",

            pady=25

        )

    # ==========================================
    # MAIN CONTENT
    # ==========================================

    def create_main_content(self):

        self.main_content = ctk.CTkFrame(

            self,

            corner_radius=0,

            fg_color=(

                "#F1F5F9",

                "#111827"

            )

        )

        self.main_content.grid(

            row=0,

            column=1,

            sticky="nsew"

        )

        self.main_content.grid_columnconfigure(

            0,

            weight=1

        )

        self.main_content.grid_rowconfigure(

            1,

            weight=1

        )

        # ======================================
        # APPLICATION HEADER
        # ======================================

        self.header = ctk.CTkFrame(

            self.main_content,

            height=75,

            corner_radius=0

        )

        self.header.grid(

            row=0,

            column=0,

            sticky="ew"

        )

        self.header.grid_propagate(False)

        self.header.grid_columnconfigure(

            0,

            weight=1

        )

        # ======================================
        # PAGE TITLE
        # ======================================

        self.page_title = ctk.CTkLabel(

            self.header,

            text="Dashboard",

            font=("Arial", 25, "bold")

        )

        self.page_title.grid(

            row=0,

            column=0,

            sticky="w",

            padx=25,

            pady=20

        )

        # ======================================
        # DARK MODE / LIGHT MODE BUTTON
        # ======================================

        self.theme_button = ctk.CTkButton(

            self.header,

            text=self.get_theme_button_text(),

            width=110,

            fg_color=self.theme_colors["primary"],

            hover_color=self.theme_colors["hover"],

            command=self.toggle_theme

        )

        self.theme_button.grid(

            row=0,

            column=1,

            padx=25,

            pady=20

        )

        # ======================================
        # PAGE CONTAINER
        # ======================================

        self.page_container = ctk.CTkFrame(

            self.main_content,

            fg_color="transparent"

        )

        self.page_container.grid(

            row=1,

            column=0,

            sticky="nsew",

            padx=20,

            pady=20

        )

        self.page_container.grid_columnconfigure(

            0,

            weight=1

        )

        self.page_container.grid_rowconfigure(

            0,

            weight=1

        )

    # ==========================================
    # THEME BUTTON TEXT
    # ==========================================

    def get_theme_button_text(self):

        if ctk.get_appearance_mode() == "Dark":

            return "Light Mode"

        return "Dark Mode"

    # ==========================================
    # REFRESH NAVIGATION COLORS
    # ==========================================

    def refresh_navigation_colors(self):

        # UPDATE SIDEBAR COLOR

        self.sidebar.configure(

            fg_color=self.theme_colors["sidebar"]

        )

        # UPDATE NAVIGATION BUTTONS

        for name, button in (

            self.navigation_buttons.items()

        ):

            button.configure(

                fg_color=(

                    self.theme_colors["primary"]

                    if name == self.current_page_name

                    else "transparent"

                ),

                hover_color=self.theme_colors["hover"]

            )

        # UPDATE HEADER THEME BUTTON

        self.theme_button.configure(

            text=self.get_theme_button_text(),

            fg_color=self.theme_colors["primary"],

            hover_color=self.theme_colors["hover"]

        )

    # ==========================================
    # PAGE NAVIGATION
    # ==========================================

    def show_page(self, page_name):

        self.current_page_name = page_name

        # ======================================
        # UPDATE PAGE TITLE
        # ======================================

        self.page_title.configure(

            text=page_name

        )

        # ======================================
        # UPDATE ACTIVE NAVIGATION BUTTON
        # ======================================

        self.refresh_navigation_colors()

        # ======================================
        # REMOVE PREVIOUS PAGE
        # ======================================

        if self.current_page is not None:

            self.current_page.destroy()

            self.current_page = None

        # ======================================
        # DASHBOARD MANAGEMENT
        # ======================================

        if page_name == "Dashboard":

            self.current_page = DashboardFrame(

                self.page_container

            )

        # ======================================
        # PATIENT MANAGEMENT
        # ======================================

        elif page_name == "Patients":

            self.current_page = PatientManagementFrame(

                self.page_container

            )

        # ======================================
        # DOCTOR MANAGEMENT
        # ======================================

        elif page_name == "Doctors":

            self.current_page = DoctorManagementFrame(

                self.page_container

            )

        # ======================================
        # APPOINTMENT MANAGEMENT
        # ======================================

        elif page_name == "Appointments":

            self.current_page = AppointmentManagementFrame(

                self.page_container

            )

        # ======================================
        # ADMISSION & DISCHARGE MANAGEMENT
        # ======================================

        elif page_name == "Admission & Discharge":

            self.current_page = AdmissionManagementFrame(

                self.page_container

            )

        # ======================================
        # BILLING MANAGEMENT
        # ======================================

        elif page_name == "Billing":

            self.current_page = BillingManagementFrame(

                self.page_container

            )

        # ======================================
        # MEDICAL RECORDS MANAGEMENT
        # ======================================

        elif page_name == "Medical Records":

            self.current_page = MedicalRecordManagementFrame(

                self.page_container

            )

        # ======================================
        # CALENDAR MANAGEMENT
        # ======================================

        elif page_name == "Calendar":

            self.current_page = CalendarManagementFrame(

                self.page_container

            )

        # ======================================
        # SETTINGS MANAGEMENT
        # ======================================

        elif page_name == "Settings":

            self.current_page = SettingsManagementFrame(

                self.page_container

            )

        # ======================================
        # FALLBACK PAGE
        # ======================================

        else:

            self.current_page = ctk.CTkFrame(

                self.page_container

            )

            ctk.CTkLabel(

                self.current_page,

                text=page_name,

                font=("Arial", 30, "bold")

            ).pack(

                pady=(70, 15)

            )

            ctk.CTkLabel(

                self.current_page,

                text="Module Under Development",

                font=("Arial", 16),

                text_color=(

                    "#64748B",

                    "#94A3B8"

                )

            ).pack(

                pady=10

            )

        # ======================================
        # DISPLAY SELECTED PAGE
        # ======================================

        self.current_page.grid(

            row=0,

            column=0,

            sticky="nsew"

        )

        # ======================================
        # APPLY TABLE STYLING
        # ======================================

        self.configure_table_style()

        self.update_table_status_colors(

            self.current_page

        )

    # ==========================================
    # APPLY SAVED APPLICATION SETTINGS
    # ==========================================

    def apply_saved_settings(self):

        # ======================================
        # LOAD LATEST DATABASE SETTINGS
        # ======================================

        self.preferences = get_settings()

        self.current_appearance = (

            self.preferences["appearance_mode"]

        )

        self.current_theme = (

            self.preferences["color_theme"]

        )

        self.theme_colors = get_theme_colors(

            self.current_theme

        )

        # ======================================
        # APPLY APPEARANCE
        # ======================================

        ctk.set_appearance_mode(

            self.current_appearance

        )

        # ======================================
        # APPLY COLOR THEME
        # ======================================

        self.configure_color_theme()

        # ======================================
        # UPDATE TABLE STYLE
        # ======================================

        self.configure_table_style()

        # ======================================
        # UPDATE SIDEBAR AND HEADER
        # ======================================

        self.refresh_navigation_colors()

        self.last_resolved_appearance = (

            ctk.get_appearance_mode()

        )

        # ======================================
        # REFRESH CURRENT PAGE
        # ======================================

        self.after_idle(

            lambda: self.show_page(

                self.current_page_name

            )

        )

        # ======================================
        # SETTINGS SUCCESS MESSAGE
        # ======================================

        messagebox.showinfo(

            "Settings Saved",

            "Your application preferences have "
            "been saved successfully.\n\n"

            f"Appearance: {self.current_appearance}\n"

            f"Theme: {self.theme_colors['name']}"

        )

    # ==========================================
    # DARK MODE / LIGHT MODE TOGGLE
    # ==========================================

    def toggle_theme(self):

        current_mode = (

            ctk.get_appearance_mode()

        )

        new_mode = (

            "Dark"

            if current_mode == "Light"

            else "Light"

        )

        # ======================================
        # SAVE APPEARANCE TO DATABASE
        # ======================================

        success, message = save_appearance_mode(

            new_mode

        )

        if not success:

            messagebox.showerror(

                "Settings Error",

                message

            )

            return

        # ======================================
        # UPDATE APPLICATION STATE
        # ======================================

        self.current_appearance = new_mode

        self.preferences = get_settings()

        # ======================================
        # APPLY APPEARANCE
        # ======================================

        ctk.set_appearance_mode(

            new_mode

        )

        self.last_resolved_appearance = (

            ctk.get_appearance_mode()

        )

        # ======================================
        # UPDATE TABLE STYLE
        # ======================================

        self.configure_table_style()

        self.refresh_navigation_colors()

        # ======================================
        # UPDATE CURRENT PAGE STATUS COLORS
        # ======================================

        if self.current_page is not None:

            self.update_table_status_colors(

                self.current_page

            )

        # ======================================
        # REFRESH SETTINGS SCREEN IF OPEN
        # ======================================

        if self.current_page_name == "Settings":

            self.show_page("Settings")

    # ==========================================
    # MONITOR SYSTEM APPEARANCE
    # ==========================================

    def monitor_system_appearance(self):

        current_mode = (

            ctk.get_appearance_mode()

        )

        if current_mode != self.last_resolved_appearance:

            self.last_resolved_appearance = (

                current_mode

            )

            self.configure_table_style()

            self.refresh_navigation_colors()

            if self.current_page is not None:

                self.update_table_status_colors(

                    self.current_page

                )

        self.after(

            750,

            self.monitor_system_appearance

        )


# ==========================================
# APPLICATION ENTRY POINT
# ==========================================

if __name__ == "__main__":

    # ======================================
    # INITIALIZE CORE DATABASE TABLES
    # ======================================

    initialize_database()

    # ======================================
    # AUTOMATIC BILLING DATABASE MIGRATION
    # ======================================

    migrate_billing_database()

    # ======================================
    # START HOSPITAL MANAGEMENT SYSTEM
    # ======================================

    app = HospitalManagementApp()

    # ======================================
    # RUN APPLICATION
    # ======================================

    app.mainloop()