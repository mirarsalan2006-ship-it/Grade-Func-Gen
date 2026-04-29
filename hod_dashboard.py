import customtkinter as ctk
import requests
import threading
import base64
import config
from ui_components import NavButton, StatCard, ModernTreeview

# Charting Libraries
try: 
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    import matplotlib.pyplot as plt
except ImportError: 
    pass 

class HODDashboard(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color=config.C_BG_MAIN, corner_radius=0)
        self.controller = controller
        self.current_view = "Analytics"
        self.is_loading = False
        
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- SIDEBAR (Left) ---
        self.sidebar = ctk.CTkFrame(self, width=260, corner_radius=0, fg_color=config.C_BG_SIDEBAR, border_width=1, border_color=config.C_BORDER)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        ctk.CTkLabel(self.sidebar, text="HOD PANEL", font=("Roboto", 24, "bold"), text_color=config.C_TEXT_MAIN).pack(pady=(40, 5))
        ctk.CTkLabel(self.sidebar, text="Executive Overview", font=("Roboto", 12), text_color=config.C_TEXT_SUB).pack(pady=(0, 40))
        
        self.btn_an = NavButton(self.sidebar, "Dashboard", config.ICONS['dashboard'], lambda: self.set_view("Analytics"), True)
        self.btn_an.pack(fill="x", padx=15, pady=5)
        
        self.btn_merit = NavButton(self.sidebar, "Merit List", "🏆", lambda: self.set_view("Merit"))
        self.btn_merit.pack(fill="x", padx=15, pady=5)
        
        ctk.CTkFrame(self.sidebar, height=1, fg_color=config.C_BORDER).pack(side="bottom", fill="x", padx=20, pady=20)
        ctk.CTkButton(self.sidebar, text=f"{config.ICONS['logout']}  Sign Out", fg_color="transparent", 
                      text_color=config.C_DANGER, hover_color="#fee2e2", 
                      command=self.controller.logout).pack(side="bottom", pady=10)

        # --- MAIN CONTENT (Right) ---
        self.content_area = ctk.CTkFrame(self, fg_color="transparent")
        self.content_area.grid(row=0, column=1, sticky="nsew", padx=30, pady=30)
        
        self.view_frame = None
        self.set_view("Analytics")

    def set_view(self, view_name):
        self.current_view = view_name
        
        # Update Sidebar Styling
        is_an = (view_name == "Analytics")
        self.btn_an.configure(fg_color=config.C_PRIMARY if is_an else "transparent", text_color="white" if is_an else config.C_TEXT_MAIN)
        self.btn_merit.configure(fg_color=config.C_PRIMARY if not is_an else "transparent", text_color="white" if not is_an else config.C_TEXT_MAIN)

        # --- THE FIX: Ruthlessly clear the entire content area ---
        for widget in self.content_area.winfo_children():
            widget.destroy()
            
        # Clear the python reference just to be safe
        self.view_frame = None 

        # Render the new view
        if is_an: 
            self.render_analytics()
        else: 
            self.render_merit()

    # ==========================
    #      VIEW 1: ANALYTICS
    # ==========================
    def render_analytics(self):
        self.view_frame = ctk.CTkScrollableFrame(self.content_area, fg_color="transparent")
        self.view_frame.pack(fill="both", expand=True)
        
        # 1. Header Row
        h = ctk.CTkFrame(self.view_frame, fg_color="transparent")
        h.pack(fill="x", pady=(0, 20))
        
        title_box = ctk.CTkFrame(h, fg_color="transparent")
        title_box.pack(side="left")
        ctk.CTkLabel(title_box, text="Academic Dashboard", font=("Roboto", 28, "bold"), text_color=config.C_TEXT_MAIN).pack(anchor="w")
        ctk.CTkLabel(title_box, text="Real-time performance metrics", font=("Roboto", 14), text_color=config.C_TEXT_SUB).pack(anchor="w")
        
        # Filter
        filter_box = ctk.CTkFrame(h, fg_color=config.C_BG_CARD, border_width=1, border_color=config.C_BORDER, corner_radius=8)
        filter_box.pack(side="right", ipady=5, ipadx=10)
        ctk.CTkLabel(filter_box, text="Semester:", font=("Roboto", 12, "bold"), text_color=config.C_TEXT_MAIN).pack(side="left", padx=10)
        self.an_sem = ctk.CTkComboBox(filter_box, values=[f"Semester {i}" for i in range(1, 9)], width=150, command=self.refresh_analytics)
        self.an_sem.pack(side="right", padx=5)

        # 2. KPI Cards Row (4 Cards)
        # FIX: Changed from local variable 'stats_frame' to 'self.stats_frame'
        self.stats_frame = ctk.CTkFrame(self.view_frame, fg_color="transparent")
        self.stats_frame.pack(fill="x", pady=(0, 20))
        self.stats_frame.grid_columnconfigure((0,1,2,3), weight=1)
        
        # Initial Cards
        self.card_total = StatCard(self.stats_frame, "Total Students", "-", config.C_PRIMARY, config.ICONS['users'])
        self.card_total.grid(row=0, column=0, padx=(0, 10), sticky="ew")
        
        self.card_pass = StatCard(self.stats_frame, "Pass Rate", "-%", config.C_SUCCESS, "✅")
        self.card_pass.grid(row=0, column=1, padx=10, sticky="ew")
        
        self.card_fail = StatCard(self.stats_frame, "Failed", "-", config.C_DANGER, "⚠️")
        self.card_fail.grid(row=0, column=2, padx=10, sticky="ew")

        self.card_avg = StatCard(self.stats_frame, "Avg SGPA", "-", "#8b5cf6", "🎓") 
        self.card_avg.grid(row=0, column=3, padx=(10, 0), sticky="ew")

        # 3. Charts Area (Split 50/50)
        charts_row = ctk.CTkFrame(self.view_frame, fg_color="transparent")
        charts_row.pack(fill="x", pady=(0, 20)) # Removed expand=True, locked to X axis
        charts_row.grid_columnconfigure((0,1), weight=1)
        charts_row.grid_rowconfigure(0, weight=1)

        # Chart 1: Pass/Fail Donut
        self.chart1_frame = ctk.CTkFrame(charts_row, fg_color=config.C_BG_CARD, border_width=1, border_color=config.C_BORDER)
        self.chart1_frame.grid(row=0, column=0, padx=(0, 10), sticky="nsew")
        ctk.CTkLabel(self.chart1_frame, text="Pass vs Fail Ratio", font=("Roboto", 14, "bold"), text_color=config.C_TEXT_MAIN).pack(pady=15)
        self.chart1_canvas = ctk.CTkFrame(self.chart1_frame, fg_color="transparent")
        self.chart1_canvas.pack(fill="both", expand=True, padx=10, pady=10)

        # Chart 2: Grade Distribution Bar
        self.chart2_frame = ctk.CTkFrame(charts_row, fg_color=config.C_BG_CARD, border_width=1, border_color=config.C_BORDER)
        self.chart2_frame.grid(row=0, column=1, padx=(10, 0), sticky="nsew")
        ctk.CTkLabel(self.chart2_frame, text="Grade Distribution (SGPA)", font=("Roboto", 14, "bold"), text_color=config.C_TEXT_MAIN).pack(pady=15)
        self.chart2_canvas = ctk.CTkFrame(self.chart2_frame, fg_color="transparent")
        self.chart2_canvas.pack(fill="both", expand=True, padx=10, pady=10)

        self.chart3_frame = ctk.CTkFrame(self.view_frame, fg_color=config.C_BG_CARD, border_width=1, border_color=config.C_BORDER)
        self.chart3_frame.pack(fill="x", pady=(20, 0), ipady=10)
        ctk.CTkLabel(self.chart3_frame, text="Subject Bottleneck Analysis (Failure Rate %)", font=("Roboto", 14, "bold"), text_color=config.C_TEXT_MAIN).pack(pady=10)
        
        self.chart3_canvas = ctk.CTkFrame(self.chart3_frame, fg_color="transparent", height=250)
        self.chart3_canvas.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.refresh_analytics()
        
        self.refresh_analytics()

    def refresh_analytics(self, event=None):
        sem = self.an_sem.get().replace(" ", "_")
        threading.Thread(target=self._fetch_analytics_thread, args=(sem,), daemon=True).start()

    def _fetch_analytics_thread(self, sem):
        try:
            d = requests.get(f"{config.FIREBASE_URL}/students/{sem}.json").json()
            if d:
                records = d.values()
                
                p_count = sum(1 for r in records if r.get("Status") == "PASS")
                f_count = sum(1 for r in records if r.get("Status") != "PASS")
                total = p_count + f_count
                
                sgpas = [float(r.get("SGPA", 0)) for r in records if r.get("Status") == "PASS"]
                avg_sgpa = sum(sgpas) / len(sgpas) if sgpas else 0.0
                
                grades = {"O":0, "A":0, "B":0, "C":0, "D":0}
                subject_stats = {} # <--- NEW DICTIONARY
                
                for r in records:
                    # Tally SGPA Grades
                    s = float(r.get("SGPA", 0))
                    if r.get("Status") == "PASS":
                        if s >= 9.5: grades["O"] += 1
                        elif s >= 8.5: grades["A"] += 1
                        elif s >= 7.5: grades["B"] += 1
                        elif s >= 6.5: grades["C"] += 1
                        else: grades["D"] += 1
                    
                    # --- NEW: Tally Subject Failures ---
                    for sub in r.get("Subjects", []):
                        sub_name = sub.get("Name", "Unknown")
                        if sub_name not in subject_stats:
                            subject_stats[sub_name] = {"total": 0, "fails": 0}
                        subject_stats[sub_name]["total"] += 1
                        if sub.get("Status") == "FAIL":
                            subject_stats[sub_name]["fails"] += 1

                # Note the added subject_stats argument at the end here
                self.after(0, lambda: self._update_ui_analytics(total, p_count, f_count, avg_sgpa, grades, subject_stats))
            else:
                self.after(0, lambda: self._update_ui_analytics(0, 0, 0, 0, {}, {}))
        except: pass

    def _update_ui_analytics(self, t, p, f, avg, grades, subj_stats):
        if self.current_view != "Analytics" or not self.winfo_exists(): return

        for w in self.stats_frame.winfo_children(): w.destroy()
        
        rate = f"{int((p/t)*100)}%" if t > 0 else "0%"
        
        StatCard(self.stats_frame, "Total Students", str(t), config.C_PRIMARY, config.ICONS['users']).grid(row=0, column=0, padx=(0, 10), sticky="ew")
        StatCard(self.stats_frame, "Pass Rate", rate, config.C_SUCCESS, "✅").grid(row=0, column=1, padx=10, sticky="ew")
        StatCard(self.stats_frame, "Failed", str(f), config.C_DANGER, "⚠️").grid(row=0, column=2, padx=10, sticky="ew")
        StatCard(self.stats_frame, "Avg SGPA", f"{avg:.2f}", "#8b5cf6", "🎓").grid(row=0, column=3, padx=(10, 0), sticky="ew")

        self._draw_donut(p, f)
        self._draw_bar(grades)
        self._draw_bottleneck(subj_stats) # <--- NEW CALL

    def _draw_donut(self, p, f):
        for w in self.chart1_canvas.winfo_children(): w.destroy()
        if p+f == 0: return

        fig = Figure(figsize=(4, 4), dpi=100, facecolor=config.C_BG_CARD)
        ax = fig.add_subplot(111)
        
        # Donut Chart
        wedges, texts, autotexts = ax.pie([p, f], labels=['Pass', 'Fail'], colors=[config.C_SUCCESS, config.C_DANGER], 
               autopct='%1.1f%%', startangle=90, pctdistance=0.85, 
               wedgeprops=dict(width=0.4, edgecolor='white'))
        
        # Styling
        plt.setp(texts, size=10, weight="bold", color=config.C_TEXT_MAIN)
        plt.setp(autotexts, size=9, weight="bold", color="white")
        
        # Center Circle Label
        ax.text(0, 0, f"{p+f}\nStudents", ha='center', va='center', fontsize=12, fontweight='bold', color=config.C_TEXT_SUB)

        canvas = FigureCanvasTkAgg(fig, master=self.chart1_canvas)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    def _draw_bar(self, data):
        for w in self.chart2_canvas.winfo_children(): w.destroy()
        if not data: return

        fig = Figure(figsize=(4, 4), dpi=100, facecolor=config.C_BG_CARD)
        ax = fig.add_subplot(111)
        
        labels = list(data.keys())
        values = list(data.values())
        
        bars = ax.bar(labels, values, color=config.C_PRIMARY, width=0.5)
        
        # Remove borders
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_visible(False)
        ax.spines['bottom'].set_color('#ccc')
        ax.tick_params(axis='x', colors=config.C_TEXT_SUB)
        ax.tick_params(axis='y', colors=config.C_TEXT_SUB)
        ax.set_yticks([]) 

        # Add numbers
        for bar in bars:
            height = bar.get_height()
            if height > 0:
                ax.text(bar.get_x() + bar.get_width()/2., height,
                        f'{int(height)}', ha='center', va='bottom', fontsize=9, color=config.C_TEXT_MAIN)

        canvas = FigureCanvasTkAgg(fig, master=self.chart2_canvas)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    # ==========================
    #      VIEW 2: MERIT LIST
    # ==========================
    def render_merit(self):
        self.view_frame = ctk.CTkFrame(self.content_area, fg_color="transparent")
        self.view_frame.pack(fill="both", expand=True)
        
        # Header
        h = ctk.CTkFrame(self.view_frame, fg_color="transparent")
        h.pack(fill="x", pady=(0, 20))
        ctk.CTkLabel(h, text="Top Performers", font=("Roboto", 28, "bold"), text_color=config.C_TEXT_MAIN).pack(side="left")
        
        # Toolbar
        bar = ctk.CTkFrame(self.view_frame, fg_color=config.C_BG_CARD, height=60, border_width=1, border_color=config.C_BORDER)
        bar.pack(fill="x", pady=(0, 20), ipady=5)
        
        ctk.CTkLabel(bar, text="Filter:", font=("Roboto", 14, "bold"), text_color=config.C_TEXT_MAIN).pack(side="left", padx=20)
        self.me_sem = ctk.CTkComboBox(bar, values=[f"Semester {i}" for i in range(1, 9)], width=200, command=self.load_merit)
        self.me_sem.pack(side="left")
        
        self.refresh_btn = ctk.CTkButton(bar, text="Refresh List", command=self.load_merit, width=120, fg_color=config.C_PRIMARY)
        self.refresh_btn.pack(side="right", padx=20)
        
        # Loading Bar
        self.progress = ctk.CTkProgressBar(self.view_frame, height=4, width=300, orientation="horizontal", progress_color=config.C_PRIMARY)
        self.progress.set(0)

        # Table
        t_frame = ctk.CTkFrame(self.view_frame, fg_color="transparent")
        t_frame.pack(fill="both", expand=True)
        
        self.tree = ModernTreeview(t_frame, columns=("RANK", "STUDENT NAME", "GR NUMBER", "SGPA", "FACULTY"))
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", self.on_row_click)
        
        self.load_merit()

    def load_merit(self, event=None):
        if self.is_loading: return
        self.is_loading = True
        
        self.refresh_btn.configure(state="disabled", text="Loading...")
        self.progress.pack(pady=(0, 10))
        self.progress.start()
        
        sem = self.me_sem.get().replace(" ", "_")
        threading.Thread(target=self._fetch_merit_thread, args=(sem,), daemon=True).start()

    def _fetch_merit_thread(self, sem):
        try:
            d = requests.get(f"{config.FIREBASE_URL}/students/{sem}.json").json()
            data = []
            if d:
                records = d.values()
                passed = [r for r in records if r.get("Status") == "PASS"]
                data = sorted(passed, key=lambda x: float(x.get("SGPA", 0)), reverse=True)
            self.after(0, lambda: self._populate_merit(data))
        except: 
            self.after(0, lambda: self._populate_merit([]))

    def _populate_merit(self, data):
        self.progress.stop()
        self.progress.pack_forget()
        self.is_loading = False
        
        # Safety Check
        if self.current_view != "Merit" or not self.winfo_exists(): return
        
        self.refresh_btn.configure(state="normal", text="Refresh List")
        self.tree.delete(*self.tree.get_children())
        if data:
            for i, s in enumerate(data):
                self.tree.insert("", "end", values=(i+1, s.get("Name", "").upper(), s.get("GR No", ""), s.get("SGPA", "0.00"), s.get("Teacher_ID", "N/A")))

    def on_row_click(self, event):
        item = self.tree.selection()
        if not item: return
        vals = self.tree.item(item, "values")
        gr = vals[2]
        sem = self.me_sem.get().replace(" ", "_")
        threading.Thread(target=self._open_report_thread, args=(sem, gr), daemon=True).start()

    def _open_report_thread(self, sem, gr):
        try:
            d = requests.get(f"{config.FIREBASE_URL}/students/{sem}/{gr}.json").json()
            if d and "Subjects" in d:
                temp = None
                if d.get("PhotoStr"):
                    try:
                        with open("temp_view.jpg", "wb") as f: f.write(base64.b64decode(d["PhotoStr"]))
                        temp = "temp_view.jpg"
                    except: pass
                self.controller.generate_single_result(d["Name"], d["GR No"], "IT", d["Subjects"], temp)
        except: pass

    def _draw_bottleneck(self, subj_stats):
        for w in self.chart3_canvas.winfo_children(): w.destroy()
        if not subj_stats: return

        fig = Figure(figsize=(8, 3), dpi=100, facecolor=config.C_BG_CARD)
        ax = fig.add_subplot(111)
        
        labels = []
        fail_rates = []
        
        for name, data in subj_stats.items():
            # If the subject name is too long, shrink it to an acronym for the chart labels
            short_name = "".join([word[0] for word in name.split()]).upper() if len(name) > 15 else name
            labels.append(short_name)
            
            rate = (data["fails"] / data["total"] * 100) if data["total"] > 0 else 0
            fail_rates.append(rate)
            
        bars = ax.bar(labels, fail_rates, color=config.C_DANGER, width=0.4)
        
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_visible(False)
        ax.spines['bottom'].set_color('#ccc')
        ax.tick_params(axis='x', colors=config.C_TEXT_SUB, rotation=0)
        ax.tick_params(axis='y', colors=config.C_TEXT_SUB)
        ax.set_yticks([]) 

        # Put the percentage number floating right above the red bar
        for bar in bars:
            height = bar.get_height()
            if height > 0:
                ax.text(bar.get_x() + bar.get_width()/2., height,
                        f'{int(height)}%', ha='center', va='bottom', fontsize=9, color=config.C_TEXT_MAIN)

        canvas = FigureCanvasTkAgg(fig, master=self.chart3_canvas)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)