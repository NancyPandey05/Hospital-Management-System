import sys
from pathlib import Path


# ==========================================
# APPLICATION INFORMATION
# ==========================================

APP_NAME = "Hospital Management System"
APP_VERSION = "1.0.0"

SUBJECT = "BBAT104 - Fundamentals of TQM"
ACADEMIC_SESSION = "2026-27"
QUALITY_GOAL = "Q03 - Improve Usability"


# ==========================================
# PROJECT PATHS
# ==========================================

# Support both normal Python and Windows EXE
if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent


# ==========================================
# DATA AND ASSETS DIRECTORIES
# ==========================================

DATA_DIR = BASE_DIR / "data"
ASSETS_DIR = BASE_DIR / "assets"

DATABASE_PATH = DATA_DIR / "hospital.db"

DATA_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# WINDOW SETTINGS
# ==========================================

WINDOW_WIDTH = 1400
WINDOW_HEIGHT = 850

MIN_WINDOW_WIDTH = 1000
MIN_WINDOW_HEIGHT = 650


# ==========================================
# DEFAULT APPEARANCE
# ==========================================

DEFAULT_APPEARANCE = "Light"
DEFAULT_THEME = "blue"


# ==========================================
# APPLICATION COLORS
# ==========================================

PRIMARY_COLOR = "#2563EB"
SECONDARY_COLOR = "#0F172A"

SUCCESS_COLOR = "#16A34A"
ERROR_COLOR = "#DC2626"
WARNING_COLOR = "#F59E0B"
INFO_COLOR = "#0891B2"