import os
import sys
import customtkinter as ctk

# --- DESIGN SYSTEM (Light Mode) ---
APP_NAME = "GradeFuncGen"
THEME_MODE = "Light" 
COLOR_THEME = "blue"

# Color Palette (Clean Enterprise Light)
C_PRIMARY = "#2563eb"       # Standard Blue
C_PRIMARY_HOVER = "#1d4ed8"
C_BG_MAIN = "#f1f5f9"       # Very Light Blue-Grey (Main Background)
C_BG_SIDEBAR = "#ffffff"    # White Sidebar
C_BG_CARD = "#ffffff"       # White Cards
C_TEXT_MAIN = "#0f172a"     # Dark Slate (Almost Black)
C_TEXT_SUB = "#64748b"      # Muted Slate
C_BORDER = "#e2e8f0"        # Light Grey Border

# Status Colors
C_SUCCESS = "#10b981"       # Emerald Green
C_DANGER = "#ef4444"        # Red

# --- PATHS ---
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

FIREBASE_URL = "https://theemfuncgen-default-rtdb.asia-southeast1.firebasedatabase.app/" 
LOGO_FILE = resource_path("logo.png")

# --- ICONS ---
ICONS = {
    "dashboard": "📊", "users": "👥", "settings": "⚙️", "logout": "🚪",
    "search": "🔍", "add": "➕", "delete": "🗑️", "save": "💾", "upload": "☁️"
}