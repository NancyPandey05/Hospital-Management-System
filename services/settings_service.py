from database import get_connection

from config import (
    DEFAULT_APPEARANCE,
    DEFAULT_THEME
)


# ==========================================
# SUPPORTED APPEARANCE MODES
# ==========================================

APPEARANCE_MODES = (
    "Light",
    "Dark",
    "System"
)


# ==========================================
# AVAILABLE COLOR THEMES
# ==========================================

COLOR_THEMES = {

    "blue": {

        "name": "Ocean Blue",
        "primary": "#2563EB",
        "hover": "#1D4ED8",
        "sidebar": "#0F172A",
        "accent": "#60A5FA",
        "ctk_theme": "blue"

    },

    "green": {

        "name": "Medical Green",
        "primary": "#16A34A",
        "hover": "#15803D",
        "sidebar": "#052E16",
        "accent": "#4ADE80",
        "ctk_theme": "green"

    },

    "purple": {

        "name": "Royal Purple",
        "primary": "#7C3AED",
        "hover": "#6D28D9",
        "sidebar": "#2E1065",
        "accent": "#A78BFA",
        "ctk_theme": "blue"

    }

}


# ==========================================
# DEFAULT SETTINGS
# ==========================================

DEFAULT_SETTINGS = {

    "appearance_mode": DEFAULT_APPEARANCE,

    "color_theme": DEFAULT_THEME

}


# ==========================================
# GET ALL SETTINGS
# ==========================================

def get_settings():

    connection = get_connection()

    try:

        rows = connection.execute("""

            SELECT
                setting_key,
                setting_value

            FROM settings

        """).fetchall()

        settings = DEFAULT_SETTINGS.copy()

        for row in rows:

            settings[row["setting_key"]] = (
                row["setting_value"]
            )

        # Validate stored appearance

        if settings["appearance_mode"] not in APPEARANCE_MODES:

            settings["appearance_mode"] = (
                DEFAULT_APPEARANCE
            )

        # Validate stored theme

        if settings["color_theme"] not in COLOR_THEMES:

            settings["color_theme"] = (
                DEFAULT_THEME
            )

        return settings

    finally:

        connection.close()


# ==========================================
# GET INDIVIDUAL SETTING
# ==========================================

def get_setting(setting_key, default=None):

    settings = get_settings()

    return settings.get(
        setting_key,
        default
    )


# ==========================================
# VALIDATE SETTINGS
# ==========================================

def validate_settings(
    appearance_mode,
    color_theme
):

    if appearance_mode not in APPEARANCE_MODES:

        raise ValueError(
            "Invalid appearance mode."
        )

    if color_theme not in COLOR_THEMES:

        raise ValueError(
            "Invalid color theme."
        )

    return True


# ==========================================
# SAVE APPLICATION SETTINGS
# ==========================================

def save_settings(
    appearance_mode,
    color_theme
):

    try:

        validate_settings(
            appearance_mode,
            color_theme
        )

    except ValueError as error:

        return False, str(error)

    connection = get_connection()

    try:

        connection.execute(
            "BEGIN IMMEDIATE"
        )

        preferences = [

            (
                "appearance_mode",
                appearance_mode
            ),

            (
                "color_theme",
                color_theme
            )

        ]

        connection.executemany("""

            INSERT INTO settings (

                setting_key,
                setting_value

            )

            VALUES (?, ?)

            ON CONFLICT(setting_key)

            DO UPDATE SET

                setting_value =
                    excluded.setting_value

        """, preferences)

        connection.commit()

        return True, "Settings saved successfully."

    except Exception as error:

        connection.rollback()

        return False, str(error)

    finally:

        connection.close()


# ==========================================
# SAVE APPEARANCE MODE
# ==========================================

def save_appearance_mode(appearance_mode):

    settings = get_settings()

    return save_settings(

        appearance_mode=appearance_mode,

        color_theme=settings["color_theme"]

    )


# ==========================================
# SAVE COLOR THEME
# ==========================================

def save_color_theme(color_theme):

    settings = get_settings()

    return save_settings(

        appearance_mode=settings["appearance_mode"],

        color_theme=color_theme

    )


# ==========================================
# RESET DEFAULT SETTINGS
# ==========================================

def reset_settings():

    return save_settings(

        appearance_mode=DEFAULT_APPEARANCE,

        color_theme=DEFAULT_THEME

    )


# ==========================================
# GET THEME COLORS
# ==========================================

def get_theme_colors(theme_name=None):

    if theme_name is None:

        theme_name = get_setting(

            "color_theme",

            DEFAULT_THEME

        )

    theme = COLOR_THEMES.get(

        theme_name,

        COLOR_THEMES[DEFAULT_THEME]

    )

    return theme.copy()


# ==========================================
# GET AVAILABLE THEMES
# ==========================================

def get_available_themes():

    return {

        key: value.copy()

        for key, value in COLOR_THEMES.items()

    }


# ==========================================
# GET AVAILABLE APPEARANCE MODES
# ==========================================

def get_appearance_modes():

    return list(APPEARANCE_MODES)