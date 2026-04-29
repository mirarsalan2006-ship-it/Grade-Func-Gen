import customtkinter as ctk
from tkinter import ttk
import config

class StatCard(ctk.CTkFrame):
    def __init__(self, parent, title, value, color=config.C_PRIMARY, icon="📈"):
        # White card with light border
        super().__init__(parent, fg_color=config.C_BG_CARD, corner_radius=10, border_width=1, border_color=config.C_BORDER)
        
        self.grid_columnconfigure(0, weight=1)
        
        # Header
        head = ctk.CTkFrame(self, fg_color="transparent")
        head.pack(fill="x", padx=15, pady=(15, 5))
        ctk.CTkLabel(head, text=title, font=("Roboto Medium", 12), text_color=config.C_TEXT_SUB).pack(side="left")
        # Icon color matches status color
        ctk.CTkLabel(head, text=icon, font=("Roboto", 16), text_color=color).pack(side="right")
        
        # Value (Dark Text)
        ctk.CTkLabel(self, text=str(value), font=("Roboto", 28, "bold"), text_color=config.C_TEXT_MAIN).pack(anchor="w", padx=15, pady=(0, 15))
        
        # Decorative colored line
        ctk.CTkFrame(self, height=4, fg_color=color, corner_radius=0).pack(fill="x", side="bottom")

class ModernTreeview(ttk.Treeview):
    def __init__(self, parent, columns, *args, **kwargs):
        super().__init__(parent, columns=columns, show="headings", *args, **kwargs)
        
        style = ttk.Style()
        style.theme_use("clam")
        
        # Light Theme Table Styles
        style.configure("Treeview",
                        background="white",
                        foreground=config.C_TEXT_MAIN,
                        fieldbackground="white",
                        borderwidth=0,
                        rowheight=40,
                        font=("Roboto", 11))
        
        style.configure("Treeview.Heading",
                        background="#f8fafc", # Very light grey header
                        foreground=config.C_TEXT_MAIN,
                        relief="flat",
                        font=("Roboto Medium", 11, "bold"))
        
        style.map("Treeview",
                  background=[('selected', config.C_PRIMARY)],
                  foreground=[('selected', 'white')])
        
        for col in columns:
            self.heading(col, text=col.upper())
            self.column(col, anchor="center")

class NavButton(ctk.CTkButton):
    def __init__(self, parent, text, icon, command, is_active=False):
        # Active: Blue bg, White text. Inactive: Transparent bg, Dark text
        fg = config.C_PRIMARY if is_active else "transparent"
        text_col = "white" if is_active else config.C_TEXT_MAIN
        hover = config.C_PRIMARY_HOVER if is_active else "#f1f5f9"
        
        super().__init__(parent, text=f"  {icon}   {text}", command=command,
                         height=45, corner_radius=8, anchor="w",
                         fg_color=fg, text_color=text_col,
                         hover_color=hover,
                         font=("Roboto Medium", 13))