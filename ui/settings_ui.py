import customtkinter as ctk

from tkinter import messagebox

from config import (
    APP_NAME,
    APP_VERSION,
    SUBJECT,
    ACADEMIC_SESSION,
    QUALITY_GOAL,
    DEFAULT_APPEARANCE,
    DEFAULT_THEME
)

from services.settings_service import (
    get_settings,
    save_settings,
    get_available_themes,
    get_theme_colors
)


# ==========================================
# SETTINGS MANAGEMENT
# ==========================================

class SettingsManagementFrame(ctk.CTkFrame):

    def __init__(self, master):

        super().__init__(
            master,
            fg_color="transparent"
        )

        self.saved_settings = get_settings()

        self.themes = get_available_themes()

        self.selected_appearance = (
            self.saved_settings["appearance_mode"]
        )

        self.selected_theme = (
            self.saved_settings["color_theme"]
        )

        self.appearance_buttons = {}
        self.theme_buttons = {}

        self.create_header()
        self.create_content()

        self.create_appearance_section()
        self.create_theme_section()
        self.create_preview_section()
        self.create_action_buttons()
        self.create_information_section()

        self.refresh_selection()
        self.update_preview()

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
            text="Application Settings",
            font=("Arial", 28, "bold")
        ).pack(
            anchor="w"
        )

        ctk.CTkLabel(
            header,
            text=(
                "Personalize your hospital management "
                "experience."
            ),
            font=("Arial", 14),
            text_color=("#64748B", "#94A3B8")
        ).pack(
            anchor="w",
            pady=(5, 0)
        )

    # ==========================================
    # MAIN CONTENT
    # ==========================================

    def create_content(self):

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

    # ==========================================
    # SECTION HELPER
    # ==========================================

    def create_section(
        self,
        title,
        description
    ):

        panel = ctk.CTkFrame(
            self.content,
            corner_radius=12
        )

        panel.pack(
            fill="x",
            padx=5,
            pady=(5, 15)
        )

        ctk.CTkLabel(
            panel,
            text=title,
            font=("Arial", 22, "bold")
        ).pack(
            anchor="w",
            padx=20,
            pady=(18, 4)
        )

        ctk.CTkLabel(
            panel,
            text=description,
            font=("Arial", 13),
            text_color=("#64748B", "#94A3B8"),
            wraplength=750,
            justify="left"
        ).pack(
            anchor="w",
            padx=20,
            pady=(0, 15)
        )

        return panel

    # ==========================================
    # APPEARANCE SETTINGS
    # ==========================================

    def create_appearance_section(self):

        panel = self.create_section(
            "Appearance Mode",
            "Choose how the application should look."
        )

        container = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        container.pack(
            fill="x",
            padx=15,
            pady=(0, 20)
        )

        modes = [
            (
                "Light",
                "Bright and clean interface"
            ),
            (
                "Dark",
                "Comfortable low-light interface"
            ),
            (
                "System",
                "Follow system appearance"
            )
        ]

        for index, (mode, description) in enumerate(modes):

            container.grid_columnconfigure(
                index,
                weight=1,
                uniform="appearance"
            )

            card = ctk.CTkFrame(
                container,
                corner_radius=10,
                border_width=2,
                border_color=("#CBD5E1", "#475569")
            )

            card.grid(
                row=0,
                column=index,
                sticky="nsew",
                padx=5,
                pady=5
            )

            ctk.CTkLabel(
                card,
                text=mode + " Mode",
                font=("Arial", 19, "bold")
            ).pack(
                pady=(18, 5)
            )

            ctk.CTkLabel(
                card,
                text=description,
                font=("Arial", 12),
                wraplength=180
            ).pack(
                padx=8,
                pady=5
            )

            button = ctk.CTkButton(
                card,
                text="Select",
                height=36,
                command=lambda value=mode:
                    self.select_appearance(value)
            )

            button.pack(
                fill="x",
                padx=15,
                pady=(10, 15)
            )

            self.appearance_buttons[mode] = (
                card,
                button
            )

    # ==========================================
    # SELECT APPEARANCE
    # ==========================================

    def select_appearance(self, mode):

        self.selected_appearance = mode

        self.refresh_selection()
        self.update_preview()
        self.update_pending_status()

    # ==========================================
    # CUSTOM THEME SECTION
    # ==========================================

    def create_theme_section(self):

        panel = self.create_section(
            "Custom Colour Themes",
            "Choose your preferred application colour palette."
        )

        container = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        container.pack(
            fill="x",
            padx=15,
            pady=(0, 20)
        )

        descriptions = {

            "blue": "Professional and modern",

            "green": "Healthcare-inspired design",

            "purple": "Elegant and distinctive"

        }

        for index, (key, theme) in enumerate(
            self.themes.items()
        ):

            container.grid_columnconfigure(
                index,
                weight=1,
                uniform="themes"
            )

            card = ctk.CTkFrame(
                container,
                corner_radius=12,
                border_width=2,
                border_color=("#CBD5E1", "#475569")
            )

            card.grid(
                row=0,
                column=index,
                sticky="nsew",
                padx=5,
                pady=5
            )

            colour_preview = ctk.CTkFrame(
                card,
                height=65,
                corner_radius=8,
                fg_color=theme["primary"]
            )

            colour_preview.pack(
                fill="x",
                padx=12,
                pady=12
            )

            colour_preview.pack_propagate(False)

            ctk.CTkLabel(
                colour_preview,
                text=theme["name"],
                text_color="white",
                font=("Arial", 17, "bold")
            ).pack(
                expand=True
            )

            ctk.CTkLabel(
                card,
                text=descriptions.get(key, ""),
                font=("Arial", 12),
                wraplength=180
            ).pack(
                padx=8,
                pady=5
            )

            palette = ctk.CTkFrame(
                card,
                fg_color="transparent"
            )

            palette.pack(
                pady=10
            )

            for colour in (
                theme["primary"],
                theme["hover"],
                theme["sidebar"],
                theme["accent"]
            ):

                ctk.CTkFrame(
                    palette,
                    width=26,
                    height=26,
                    corner_radius=6,
                    fg_color=colour
                ).pack(
                    side="left",
                    padx=3
                )

            button = ctk.CTkButton(
                card,
                text="Apply Theme",
                height=38,
                fg_color=theme["primary"],
                hover_color=theme["hover"],
                command=lambda value=key:
                    self.select_theme(value)
            )

            button.pack(
                fill="x",
                padx=12,
                pady=(5, 15)
            )

            self.theme_buttons[key] = (
                card,
                button
            )

    # ==========================================
    # SELECT THEME
    # ==========================================

    def select_theme(self, theme_name):

        if theme_name not in self.themes:
            messagebox.showerror(
                "Theme Error",
                "Invalid colour theme."
            )
            return

        success, message = save_settings(
            self.saved_settings["appearance_mode"],
            theme_name
        )

        if not success:
            messagebox.showerror(
                "Theme Error",
                message
            )
            return

        self.saved_settings = get_settings()

        self.selected_theme = (
            self.saved_settings["color_theme"]
        )

        self.refresh_selection()
        self.update_preview()
        self.update_pending_status()

        application = self.winfo_toplevel()

        if hasattr(application, "apply_saved_settings"):
            application.apply_saved_settings()
        else:
            messagebox.showerror(
                "Theme Error",
                "Theme saved but application integration is missing."
            )


    # ==========================================
    # LIVE PREVIEW
    # ==========================================

    def create_preview_section(self):

        panel = self.create_section(
            "Live Theme Preview",
            "Preview your selected appearance before saving."
        )

        self.preview_container = ctk.CTkFrame(
            panel,
            height=230,
            corner_radius=10
        )

        self.preview_container.pack(
            fill="x",
            padx=20,
            pady=(0, 20)
        )

        self.preview_container.pack_propagate(False)

        self.preview_sidebar = ctk.CTkFrame(
            self.preview_container,
            width=170,
            corner_radius=8
        )

        self.preview_sidebar.pack(
            side="left",
            fill="y",
            padx=8,
            pady=8
        )

        self.preview_sidebar.pack_propagate(False)

        ctk.CTkLabel(
            self.preview_sidebar,
            text="HOSPITAL",
            text_color="white",
            font=("Arial", 16, "bold")
        ).pack(
            pady=(15, 10)
        )

        self.preview_nav_button = ctk.CTkButton(
            self.preview_sidebar,
            text="Dashboard",
            width=140,
            height=35,
            text_color="white",
            command=lambda: None
        )

        self.preview_nav_button.pack(
            padx=10,
            pady=5
        )

        ctk.CTkLabel(
            self.preview_sidebar,
            text="Patients\n\nAppointments\n\nSettings",
            text_color="#CBD5E1",
            font=("Arial", 12),
            justify="left"
        ).pack(
            anchor="w",
            padx=15,
            pady=10
        )

        self.preview_main = ctk.CTkFrame(
            self.preview_container,
            corner_radius=8
        )

        self.preview_main.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 8),
            pady=8
        )

        self.preview_title = ctk.CTkLabel(
            self.preview_main,
            text="Dashboard Preview",
            font=("Arial", 20, "bold")
        )

        self.preview_title.pack(
            anchor="w",
            padx=15,
            pady=(12, 5)
        )

        self.preview_card = ctk.CTkFrame(
            self.preview_main,
            height=65,
            corner_radius=8
        )

        self.preview_card.pack(
            fill="x",
            padx=15,
            pady=8
        )

        self.preview_card.pack_propagate(False)

        ctk.CTkLabel(
            self.preview_card,
            text="Total Patients: 24",
            font=("Arial", 18, "bold"),
            text_color="white"
        ).pack(
            expand=True
        )

        self.preview_button = ctk.CTkButton(
            self.preview_main,
            text="Sample Action",
            command=lambda: None
        )

        self.preview_button.pack(
            anchor="w",
            padx=15,
            pady=8
        )

    # ==========================================
    # UPDATE LIVE PREVIEW
    # ==========================================

    def update_preview(self):

        theme = get_theme_colors(
            self.selected_theme
        )

        appearance = self.selected_appearance

        if appearance == "System":

            appearance = ctk.get_appearance_mode()

        is_dark = appearance == "Dark"

        background = (
            "#111827"
            if is_dark
            else "#F1F5F9"
        )

        content_colour = (
            "#1E293B"
            if is_dark
            else "#FFFFFF"
        )

        text_colour = (
            "#F8FAFC"
            if is_dark
            else "#0F172A"
        )

        self.preview_container.configure(
            fg_color=background
        )

        self.preview_sidebar.configure(
            fg_color=theme["sidebar"]
        )

        self.preview_main.configure(
            fg_color=content_colour
        )

        self.preview_title.configure(
            text_color=text_colour
        )

        self.preview_card.configure(
            fg_color=theme["primary"]
        )

        self.preview_nav_button.configure(
            fg_color=theme["primary"],
            hover_color=theme["hover"]
        )

        self.preview_button.configure(
            fg_color=theme["primary"],
            hover_color=theme["hover"]
        )

    # ==========================================
    # REFRESH SELECTION INDICATORS
    # ==========================================

    def refresh_selection(self):

        theme = get_theme_colors(
            self.selected_theme
        )

        for mode, widgets in (
            self.appearance_buttons.items()
        ):

            card, button = widgets

            selected = (
                mode == self.selected_appearance
            )

            card.configure(
                border_color=(
                    theme["primary"]
                    if selected
                    else ("#CBD5E1", "#475569")
                ),
                border_width=3 if selected else 2
            )

            button.configure(
                text="Selected" if selected else "Select",
                fg_color=(
                    theme["primary"]
                    if selected
                    else "#64748B"
                )
            )

        for key, widgets in self.theme_buttons.items():

            card, button = widgets

            selected = (
                key == self.selected_theme
            )

            card.configure(
                border_color=(
                    self.themes[key]["primary"]
                    if selected
                    else ("#CBD5E1", "#475569")
                ),
                border_width=3 if selected else 2
            )

            button.configure(
                text=(
                    "Selected Theme"
                    if selected
                    else "Apply Theme"
                )
            )

    # ==========================================
    # ACTION BUTTONS
    # ==========================================

    def create_action_buttons(self):

        panel = ctk.CTkFrame(
            self.content,
            corner_radius=12
        )

        panel.pack(
            fill="x",
            padx=5,
            pady=(5, 15)
        )

        self.status_label = ctk.CTkLabel(
            panel,
            text="All preferences are saved.",
            font=("Arial", 14),
            text_color="#16A34A"
        )

        self.status_label.pack(
            anchor="w",
            padx=20,
            pady=(15, 5)
        )

        buttons = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        buttons.pack(
            fill="x",
            padx=15,
            pady=15
        )

        ctk.CTkButton(
            buttons,
            text="Save Settings",
            height=42,
            fg_color="#16A34A",
            hover_color="#15803D",
            command=self.save_preferences
        ).pack(
            side="left",
            padx=5
        )

        ctk.CTkButton(
            buttons,
            text="Reset Defaults",
            height=42,
            fg_color="#D97706",
            hover_color="#B45309",
            command=self.restore_defaults
        ).pack(
            side="left",
            padx=5
        )

        ctk.CTkButton(
            buttons,
            text="Discard Changes",
            height=42,
            fg_color="#64748B",
            hover_color="#475569",
            command=self.discard_changes
        ).pack(
            side="left",
            padx=5
        )

    # ==========================================
    # UNSAVED CHANGES STATUS
    # ==========================================

    def update_pending_status(self):

        changed = (

            self.selected_appearance
            != self.saved_settings["appearance_mode"]

            or

            self.selected_theme
            != self.saved_settings["color_theme"]

        )

        self.status_label.configure(
            text=(
                "You have unsaved changes."
                if changed
                else "All preferences are saved."
            ),
            text_color=(
                "#D97706"
                if changed
                else "#16A34A"
            )
        )

    # ==========================================
    # SAVE PREFERENCES
    # ==========================================

    def save_preferences(self):

        success, message = save_settings(

            self.selected_appearance,

            self.selected_theme

        )

        if not success:

            messagebox.showerror(
                "Settings Error",
                message
            )

            return

        self.saved_settings = get_settings()

        ctk.set_appearance_mode(
            self.selected_appearance
        )

        self.update_pending_status()

        application = self.winfo_toplevel()

        if hasattr(application, "apply_saved_settings"):

            application.apply_saved_settings()

        else:

            messagebox.showinfo(
                "Settings Saved",
                "Preferences saved successfully.\n\n"
                "Application-wide colour integration "
                "is pending."
            )

    # ==========================================
    # RESET DEFAULTS
    # ==========================================

    def restore_defaults(self):

        confirmed = messagebox.askyesno(
            "Reset Settings",
            "Restore default Light Mode and Ocean Blue theme?"
        )

        if not confirmed:

            return

        self.selected_appearance = (
            DEFAULT_APPEARANCE
        )

        self.selected_theme = (
            DEFAULT_THEME
        )

        self.refresh_selection()
        self.update_preview()
        self.update_pending_status()

    # ==========================================
    # DISCARD UNSAVED CHANGES
    # ==========================================

    def discard_changes(self):

        self.saved_settings = get_settings()

        self.selected_appearance = (
            self.saved_settings["appearance_mode"]
        )

        self.selected_theme = (
            self.saved_settings["color_theme"]
        )

        self.refresh_selection()
        self.update_preview()
        self.update_pending_status()

    # ==========================================
    # APPLICATION INFORMATION
    # ==========================================

    def create_information_section(self):

        panel = self.create_section(
            "About Application",
            "Project information and quality objectives."
        )

        information = [

            ("Application Name", APP_NAME),

            ("Version", APP_VERSION),

            ("Subject", SUBJECT),

            ("Academic Session", ACADEMIC_SESSION),

            ("Quality Goal", QUALITY_GOAL),

            ("Programming Language", "Python"),

            ("User Interface", "CustomTkinter"),

            ("Database", "SQLite")

        ]

        grid = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        grid.pack(
            fill="x",
            padx=20,
            pady=(0, 20)
        )

        grid.grid_columnconfigure(
            1,
            weight=1
        )

        for index, (label, value) in enumerate(information):

            ctk.CTkLabel(
                grid,
                text=label,
                font=("Arial", 14, "bold")
            ).grid(
                row=index,
                column=0,
                sticky="w",
                padx=(0, 20),
                pady=7
            )

            ctk.CTkLabel(
                grid,
                text=value,
                font=("Arial", 14),
                wraplength=500,
                justify="left"
            ).grid(
                row=index,
                column=1,
                sticky="w",
                pady=7
            )