import customtkinter as ctk
import requests
import threading
from tkinter import messagebox
import config
from ui_components import NavButton, ModernTreeview

class ExamCellDashboard(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color=config.C_BG_MAIN, corner_radius=0)
        self.controller = controller
        self.rows = []
        self.db_data_cache = {} 
        
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- SIDEBAR ---
        self.sidebar = ctk.CTkFrame(self, width=260, corner_radius=0, fg_color=config.C_BG_SIDEBAR, border_width=1, border_color=config.C_BORDER)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        ctk.CTkLabel(self.sidebar, text="EXAM CELL", font=("Roboto", 24, "bold"), text_color=config.C_TEXT_MAIN).pack(pady=(40, 5))
        ctk.CTkLabel(self.sidebar, text="Administrator Console", font=("Roboto", 12), text_color=config.C_TEXT_SUB).pack(pady=(0, 40))
        
        self.btn_config = NavButton(self.sidebar, "Exam Configuration", config.ICONS['settings'], lambda: self.set_view("Config"), True)
        self.btn_config.pack(fill="x", padx=15, pady=5)
        
        self.btn_db = NavButton(self.sidebar, "Student Database", config.ICONS['dashboard'], lambda: self.set_view("DB"))
        self.btn_db.pack(fill="x", padx=15, pady=5)
        
        ctk.CTkFrame(self.sidebar, height=1, fg_color=config.C_BORDER).pack(side="bottom", fill="x", padx=20, pady=20)
        ctk.CTkButton(self.sidebar, text=f"{config.ICONS['logout']}  Sign Out", fg_color="transparent", 
                      text_color=config.C_DANGER, hover_color="#fee2e2", 
                      command=self.controller.logout).pack(side="bottom", pady=10)

        # --- CONTENT AREA ---
        self.content_area = ctk.CTkFrame(self, fg_color="transparent")
        self.content_area.grid(row=0, column=1, sticky="nsew", padx=30, pady=30)
        
        self.view_frame = None
        self.set_view("Config")

    def set_view(self, view_name):
        is_cfg = (view_name == "Config")
        self.btn_config.configure(fg_color=config.C_PRIMARY if is_cfg else "transparent", text_color="white" if is_cfg else config.C_TEXT_MAIN)
        self.btn_db.configure(fg_color=config.C_PRIMARY if not is_cfg else "transparent", text_color="white" if not is_cfg else config.C_TEXT_MAIN)

        if self.view_frame: self.view_frame.destroy()
        if is_cfg: self.render_config()
        else: self.render_db()

    # --- TAB 1: CONFIGURATION ---
    def render_config(self):
        self.view_frame = ctk.CTkFrame(self.content_area, fg_color="transparent")
        self.view_frame.pack(fill="both", expand=True)
        
        # Header
        h = ctk.CTkFrame(self.view_frame, fg_color="transparent")
        h.pack(fill="x", pady=(0, 20))
        ctk.CTkLabel(h, text="Exam Structure", font=("Roboto", 28, "bold"), text_color=config.C_TEXT_MAIN).pack(side="left")
        
        # Save / Add Buttons
        btn_box = ctk.CTkFrame(h, fg_color="transparent")
        btn_box.pack(side="right")
        ctk.CTkButton(btn_box, text=f"{config.ICONS['save']} Save Changes", command=self.save_cfg, 
                      fg_color=config.C_SUCCESS, width=140, height=40).pack(side="right", padx=10)
        ctk.CTkButton(btn_box, text=f"{config.ICONS['add']} Add Subject", command=self.add_row, 
                      fg_color=config.C_BG_SIDEBAR, text_color=config.C_TEXT_MAIN, border_width=1, border_color=config.C_BORDER, height=40).pack(side="right")

        # Control Bar
        ctrl = ctk.CTkFrame(self.view_frame, fg_color=config.C_BG_CARD, corner_radius=8, border_width=1, border_color=config.C_BORDER)
        ctrl.pack(fill="x", pady=(0, 20), ipady=10)
        
        ctk.CTkLabel(ctrl, text="Active Semester:", font=("Roboto", 14, "bold"), text_color=config.C_TEXT_MAIN).pack(side="left", padx=20)
        self.sem_combo = ctk.CTkComboBox(ctrl, values=[f"Semester {i}" for i in range(1, 9)], width=200)
        self.sem_combo.pack(side="left")
        
        ctk.CTkButton(ctrl, text="Load Data", command=self.start_load_cfg, fg_color=config.C_PRIMARY, width=100).pack(side="left", padx=15)

        # Table Column Headers
        grid_head = ctk.CTkFrame(self.view_frame, fg_color="transparent", height=30)
        grid_head.pack(fill="x", pady=(0, 5))
        cols = ["SUBJECT NAME", "CREDITS", "THEORY", "INTERNAL", "TERMWORK", "ORAL/PR"]
        for c in cols:
             ctk.CTkLabel(grid_head, text=c, font=("Roboto", 11, "bold"), text_color=config.C_TEXT_SUB).pack(side="left", fill="x", expand=True, padx=5)

        # Scrollable Form
        self.scroll = ctk.CTkScrollableFrame(self.view_frame, fg_color="transparent")
        self.scroll.pack(fill="both", expand=True)
        self.start_load_cfg()

    def add_row(self, data=["", "3", "80", "20", "25", "0"]):
        row = ctk.CTkFrame(self.scroll, fg_color=config.C_BG_CARD)
        row.pack(fill="x", pady=2)
        entries = []
        placeholders = ["Subject...", "Cr", "TH", "IA", "TW", "OP"]
        
        for i, val in enumerate(data):
            e = ctk.CTkEntry(row, justify="left" if i==0 else "center", border_width=0, fg_color="transparent", placeholder_text=placeholders[i], text_color=config.C_TEXT_MAIN)
            e.insert(0, val)
            e.pack(side="left", fill="x", expand=True, padx=5, pady=5)
            # Numeric validation binding
            if i > 0: e.bind("<KeyRelease>", lambda ev, w=e: self.validate_num(w))
            entries.append(e)
        self.rows.append(entries)

    def validate_num(self, widget):
        val = widget.get()
        if not val.isdigit() and val != "": widget.configure(text_color=config.C_DANGER)
        else: widget.configure(text_color=config.C_TEXT_MAIN)

    def save_cfg(self):
        threading.Thread(target=self._save_thread, daemon=True).start()

    def _save_thread(self):
        sem = self.sem_combo.get().replace(" ", "_")
        payload = []
        for r in self.rows:
            try:
                name = r[0].get()
                if not name: continue
                item = { "name": name, "cr": int(r[1].get() or 0), "max_th": int(r[2].get() or 0), "max_ia": int(r[3].get() or 0), "max_tw": int(r[4].get() or 0), "max_op": int(r[5].get() or 0) }
                payload.append(item)
            except: pass
        try:
            requests.put(f"{config.FIREBASE_URL}/exam_structure/{sem}.json", json=payload)
            self.after(0, lambda: messagebox.showinfo("Success", "Configuration Saved"))
        except: 
            self.after(0, lambda: messagebox.showerror("Error", "Network Error"))

    def start_load_cfg(self):
        for w in self.scroll.winfo_children(): w.destroy()
        self.rows = []
        threading.Thread(target=self._load_thread, daemon=True).start()

    def _load_thread(self):
        sem = self.sem_combo.get().replace(" ", "_")
        try:
            d = requests.get(f"{config.FIREBASE_URL}/exam_structure/{sem}.json").json()
            self.after(0, lambda: self._populate_cfg(d))
        except: self.after(0, lambda: self._populate_cfg(None))

    def _populate_cfg(self, data):
        if data:
            for i in data: self.add_row([i['name'], i['cr'], i['max_th'], i['max_ia'], i['max_tw'], i['max_op']])
        else: self.add_row()

    # --- TAB 2: DATABASE ---
    def render_db(self):
        self.view_frame = ctk.CTkFrame(self.content_area, fg_color="transparent")
        self.view_frame.pack(fill="both", expand=True)
        
        # Header
        h = ctk.CTkFrame(self.view_frame, fg_color="transparent")
        h.pack(fill="x", pady=(0, 20))
        ctk.CTkLabel(h, text="Student Database", font=("Roboto", 28, "bold"), text_color=config.C_TEXT_MAIN).pack(side="left")
        
        # Filter Bar
        bar = ctk.CTkFrame(self.view_frame, fg_color=config.C_BG_CARD, height=60, border_width=1, border_color=config.C_BORDER)
        bar.pack(fill="x", pady=(0, 20), ipady=5)
        
        # Left Side: Semester & Fetch
        ctk.CTkLabel(bar, text="Filter:", font=("Roboto", 14, "bold"), text_color=config.C_TEXT_MAIN).pack(side="left", padx=(20, 10))
        self.db_sem = ctk.CTkComboBox(bar, values=[f"Semester {i}" for i in range(1, 9)], width=160)
        self.db_sem.pack(side="left")
        ctk.CTkButton(bar, text="Fetch Data", command=self.start_fetch_db, fg_color=config.C_PRIMARY).pack(side="left", padx=10)
        
        # Right Side: Delete, Batch Print & Search
        # Note: Order is right-to-left
        ctk.CTkButton(bar, text="Delete Selected", command=self.delete_db, fg_color="transparent", text_color=config.C_DANGER, border_width=1, border_color=config.C_DANGER).pack(side="right", padx=20)
        
        # NEW: Batch Print Button
        ctk.CTkButton(bar, text="🖨️ Batch Print (PDF)", command=self.batch_print, fg_color=config.C_SUCCESS, hover_color="#059669").pack(side="right", padx=10)
        
        self.search_var = ctk.StringVar()
        self.search_var.trace("w", self.filter_tree)
        # Explicit Search Box
        search_entry = ctk.CTkEntry(bar, textvariable=self.search_var, placeholder_text="🔍 Search Name/GR...", width=220)
        search_entry.pack(side="right", padx=10)

        # Table
        t_frame = ctk.CTkFrame(self.view_frame, fg_color="transparent")
        t_frame.pack(fill="both", expand=True)
        self.tree = ModernTreeview(t_frame, columns=("GR NUMBER", "STUDENT NAME", "SGPA", "STATUS", "FACULTY ID"))
        self.tree.pack(fill="both", expand=True)

    def start_fetch_db(self):
        self.tree.delete(*self.tree.get_children())
        self.db_data_cache = {}
        threading.Thread(target=self._fetch_thread, daemon=True).start()

    def _fetch_thread(self):
        sem = self.db_sem.get().replace(" ", "_")
        try:
            d = requests.get(f"{config.FIREBASE_URL}/students/{sem}.json").json()
            self.after(0, lambda: self._populate_db(d))
        except: pass

    def _populate_db(self, data):
        if data:
            self.db_data_cache = data 
            self.filter_tree()
        else: messagebox.showinfo("Info", "No records found.")

    def filter_tree(self, *args):
        self.tree.delete(*self.tree.get_children())
        search_txt = self.search_var.get().lower()
        for gr, v in self.db_data_cache.items():
            if search_txt in v.get("Name", "").lower() or search_txt in str(gr).lower():
                 self.tree.insert("", "end", values=(gr, v.get("Name"), v.get("SGPA"), v.get("Status"), v.get("Teacher_ID")))

    def delete_db(self):
        sel = self.tree.selection()
        if not sel: return
        gr = self.tree.item(sel)['values'][0]
        if messagebox.askyesno("Confirm", f"Delete {gr}?"):
            threading.Thread(target=lambda: self._delete_thread(sel, gr), daemon=True).start()

    def _delete_thread(self, sel, gr):
        try:
            requests.delete(f"{config.FIREBASE_URL}/students/{self.db_sem.get().replace(' ', '_')}/{gr}.json")
            del self.db_data_cache[str(gr)]
            self.after(0, lambda: self.tree.delete(sel))
        except: pass

    def batch_print(self):
        if not self.db_data_cache:
            messagebox.showwarning("No Data", "Please 'Fetch Data' for a semester first.")
            return
            
        count = len(self.db_data_cache)
        if messagebox.askyesno("Confirm Batch", f"Generate a Master PDF for all {count} students in this list?"):
            sem = self.db_sem.get().replace(" ", "_")
            # Run in a thread so the UI doesn't freeze
            threading.Thread(target=self._batch_thread, args=(sem,), daemon=True).start()

    def _batch_thread(self, sem):
        try:
            # Try to generate the PDF
            self.controller.generate_batch_results(sem, self.db_data_cache)
            # If it works, show a success message
            self.after(0, lambda: messagebox.showinfo("Success", "Batch PDF generated successfully!"))
        except Exception as e:
            # If it fails, print the exact error to the terminal AND show a popup
            print(f"PDF ERROR: {e}")
            self.after(0, lambda: messagebox.showerror("PDF Error", f"Failed to generate PDF:\n\n{e}"))