import customtkinter as ctk
from tkinter import filedialog, messagebox
import requests
import base64
import os  # <--- Add this line right here!
import config
from PIL import Image
from ui_components import NavButton
from datetime import datetime

class TeacherPortal(ctk.CTkFrame):
    def __init__(self, parent, controller, username="Unknown"):
        super().__init__(parent, fg_color=config.C_BG_MAIN, corner_radius=0)
        self.controller = controller
        self.username = username  # <-- Save the user who logged in
        self.rows = []
        self.photo_path = None
        
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # SIDEBAR
        self.sidebar = ctk.CTkFrame(self, width=240, fg_color=config.C_BG_SIDEBAR, corner_radius=0, border_width=1, border_color=config.C_BORDER)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        ctk.CTkLabel(self.sidebar, text="FACULTY", font=("Roboto", 20, "bold"), text_color=config.C_TEXT_MAIN).pack(pady=(30, 20))
        
        self.photo_box = ctk.CTkLabel(self.sidebar, text="No Photo", width=140, height=160, fg_color="#f1f5f9", text_color="gray", corner_radius=10)
        self.photo_box.pack(pady=10)
        ctk.CTkButton(self.sidebar, text="Upload Photo", command=self.upload, width=140, fg_color=config.C_BG_CARD, border_width=1, border_color=config.C_BORDER, text_color="black", hover_color="#f1f5f9").pack(pady=5)
        
        ctk.CTkFrame(self.sidebar, height=1, fg_color=config.C_BORDER).pack(fill="x", padx=20, pady=20)
        
        NavButton(self.sidebar, "New Entry", config.ICONS['add'], self.reset, True).pack(fill="x", padx=10, pady=5)
        NavButton(self.sidebar, "Delete Entry", config.ICONS['delete'], self.delete_rec).pack(fill="x", padx=10, pady=5)
        
        ctk.CTkButton(self.sidebar, text="LOGOUT", fg_color="transparent", border_width=1, border_color=config.C_BORDER, text_color=config.C_TEXT_MAIN, command=self.controller.logout).pack(side="bottom", padx=20, pady=20, fill="x")
        ctk.CTkButton(self.sidebar, text="SAVE & PDF", command=self.save_pdf, fg_color=config.C_SUCCESS, height=40).pack(side="bottom", padx=20, pady=10, fill="x")

        # CONTENT
        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.grid(row=0, column=1, sticky="nsew", padx=30, pady=30)
        
        # Header
        top = ctk.CTkFrame(self.content, fg_color="transparent")
        top.pack(fill="x", pady=(0, 20))
        ctk.CTkLabel(top, text="Marks Entry", font=("Roboto", 24, "bold"), text_color=config.C_TEXT_MAIN).pack(side="left")
        
        search_fr = ctk.CTkFrame(top, fg_color="transparent")
        search_fr.pack(side="right")
        self.search_ent = ctk.CTkEntry(search_fr, placeholder_text="Search GR No...", width=200, fg_color="white", text_color="black")
        self.search_ent.pack(side="left", padx=5)
        ctk.CTkButton(search_fr, text="Go", width=50, command=self.search).pack(side="left")

        # Info Card
        info_card = ctk.CTkFrame(self.content, fg_color=config.C_BG_CARD, border_width=1, border_color=config.C_BORDER)
        info_card.pack(fill="x", pady=(0, 20))
        
        ctk.CTkLabel(info_card, text="Semester:", text_color="black").grid(row=0, column=0, padx=20, pady=20)
        self.sem_combo = ctk.CTkComboBox(info_card, values=[f"Semester {i}" for i in range(1, 9)], command=self.load_config, text_color="black")
        self.sem_combo.grid(row=0, column=1, padx=10)
        
        ctk.CTkLabel(info_card, text="Student Name:", text_color="black").grid(row=0, column=2, padx=20)
        self.name_ent = ctk.CTkEntry(info_card, width=250, fg_color="#f8fafc", text_color="black")
        self.name_ent.grid(row=0, column=3, padx=10)
        
        ctk.CTkLabel(info_card, text="GR No:", text_color="black").grid(row=0, column=4, padx=20)
        self.gr_ent = ctk.CTkEntry(info_card, width=150, fg_color="#f8fafc", text_color="black")
        self.gr_ent.grid(row=0, column=5, padx=10)

        # Marks Sheet
        self.sheet = ctk.CTkScrollableFrame(self.content, fg_color="transparent")
        self.sheet.pack(fill="both", expand=True)
        
        self.stats = ctk.CTkLabel(self.content, text="Total Credits: 0  |  SGPA: 0.00", font=("Roboto", 16, "bold"), text_color=config.C_PRIMARY)
        self.stats.pack(pady=10)

        self.load_config()

    def load_config(self, e=None):
        for w in self.sheet.winfo_children(): w.destroy()
        self.rows = []
        sem = self.sem_combo.get().replace(" ", "_")
        try:
            d = requests.get(f"{config.FIREBASE_URL}/exam_structure/{sem}.json").json()
            if d:
                # Header Row
                h = ctk.CTkFrame(self.sheet, height=40, fg_color=config.C_BG_CARD)
                h.pack(fill="x", pady=(0, 5))
                cols = ["Subject", "Cr", "TH", "IA", "TW", "OP", "Total", "Out", "G", "CG", "Stat"]
                for c in cols: ctk.CTkLabel(h, text=c, font=("Roboto", 11, "bold"), text_color="gray").pack(side="left", expand=True, fill="x")
                
                for item in d: self.add_row(item)
        except: pass

    def add_row(self, struct):
        row = ctk.CTkFrame(self.sheet, fg_color="transparent")
        row.pack(fill="x", pady=2)
        
        max_tot = struct['max_th'] + struct['max_ia'] + struct['max_tw'] + struct['max_op']
        vals = [struct['name'], struct['cr'], "0", "0", "0", "0", "0", max_tot, "0", "0", "PENDING"]
        ro_idx = [0, 1, 6, 7, 8, 9, 10]
        entries = []
        
        for i, v in enumerate(vals):
            # Readonly fields get a darker gray bg, others are white
            fg = "#e2e8f0" if i in ro_idx else config.C_BG_CARD
            
            e = ctk.CTkEntry(row, width=50, justify="center", fg_color=fg, border_width=0 if i in ro_idx else 1, text_color="black")
            e.insert(0, v)
            if i in ro_idx: 
                e.configure(state="disabled")
            else: 
                e.bind("<KeyRelease>", lambda ev, idx=len(self.rows): self.calc(idx))
                
                # Bind arrow keys for spreadsheet-style navigation
                e.bind("<Up>", lambda ev, r=len(self.rows), c=i: self.move_focus(ev, r, c))
                e.bind("<Down>", lambda ev, r=len(self.rows), c=i: self.move_focus(ev, r, c))
                e.bind("<Left>", lambda ev, r=len(self.rows), c=i: self.move_focus(ev, r, c))
                e.bind("<Right>", lambda ev, r=len(self.rows), c=i: self.move_focus(ev, r, c))
            
            e.pack(side="left", expand=True, fill="x", padx=1)
            entries.append(e)
            
        self.rows.append({"ent": entries, "struct": struct})

    def calc(self, idx):
        try:
            r = self.rows[idx]["ent"]
            struct = self.rows[idx]["struct"] # We pull the max marks config here
            
            th = int(r[2].get() or 0)
            ia = int(r[3].get() or 0)
            tw = int(r[4].get() or 0)
            op = int(r[5].get() or 0)
            
            tot = th + ia + tw + op
            out = int(r[7].get())
            perc = (tot/out)*100 if out > 0 else 0
            
            # --- NEW: Strict Individual Passing Logic (40% Rule) ---
            fail_th = struct['max_th'] > 0 and th < (0.4 * struct['max_th'])
            fail_ia = struct['max_ia'] > 0 and ia < (0.4 * struct['max_ia'])
            fail_tw = struct['max_tw'] > 0 and tw < (0.4 * struct['max_tw'])
            fail_op = struct['max_op'] > 0 and op < (0.4 * struct['max_op'])
            
            # If they fail ANY component, they fail the subject
            fail = fail_th or fail_ia or fail_tw or fail_op
            # -------------------------------------------------------
            
            gp = 0
            if not fail:
                if perc >= 80: gp=10
                elif perc >= 75: gp=9
                elif perc >= 70: gp=8
                elif perc >= 60: gp=7
                elif perc >= 50: gp=6
                elif perc >= 45: gp=5
                elif perc >= 40: gp=4
                
            cg = int(r[1].get()) * gp
            updates = {6: tot, 8: gp, 9: cg, 10: "FAIL" if fail else "PASS"}
            for i, val in updates.items():
                r[i].configure(state="normal")
                r[i].delete(0, "end"); r[i].insert(0, str(val))
                if i==10: r[i].configure(text_color=config.C_DANGER if fail else config.C_SUCCESS)
                r[i].configure(state="disabled")
            self.calc_stats()
        except Exception as e: 
            pass

    def calc_stats(self):
        cr = 0
        cg = 0
        has_fail = False
        
        for r in self.rows:
            try: 
                cr += int(r["ent"][1].get())
                cg += int(r["ent"][9].get())
                if r["ent"][10].get() == "FAIL":
                    has_fail = True
            except: 
                pass
                
        # --- NEW: Hide SGPA in the UI if there is a failure ---
        if has_fail:
            self.stats.configure(text=f"Total Cr: {cr}  |  Total CG: {cg}  |  SGPA: -- (FAILED)", text_color=config.C_DANGER)
        else:
            sgpa = cg/cr if cr > 0 else 0
            self.stats.configure(text=f"Total Cr: {cr}  |  Total CG: {cg}  |  SGPA: {sgpa:.2f}", text_color=config.C_PRIMARY)   

    def move_focus(self, event, r, c):
        next_r, next_c = r, c

        # Determine target row and column based on the arrow key pressed
        if event.keysym == "Up":
            next_r = r - 1
        elif event.keysym == "Down":
            next_r = r + 1
        elif event.keysym == "Left":
            next_c = c - 1
            # Wrap to previous row's last editable column (OP / index 5)
            if next_c < 2 and r > 0: 
                next_r = r - 1
                next_c = 5
        elif event.keysym == "Right":
            next_c = c + 1
            # Wrap to next row's first editable column (TH / index 2)
            if next_c > 5 and r < len(self.rows) - 1: 
                next_r = r + 1
                next_c = 2

        # Ensure the target is within the bounds of the grid
        if 0 <= next_r < len(self.rows) and 2 <= next_c <= 5:
            target_entry = self.rows[next_r]["ent"][next_c]
            target_entry.focus_set()
            
            # Auto-highlight the text so typing instantly overwrites it
            target_entry.select_range(0, "end")
            target_entry.icursor("end")
            
            # Stop the default arrow key behavior from moving the text cursor
            return "break"

    def calc_stats(self):
        cr=0; cg=0
        for r in self.rows:
            try: cr += int(r["ent"][1].get()); cg += int(r["ent"][9].get())
            except: pass
        sgpa = cg/cr if cr>0 else 0
        self.stats.configure(text=f"Total Cr: {cr}  |  Total CG: {cg}  |  SGPA: {sgpa:.2f}")

    def reset(self):
        # Clear text entries
        self.name_ent.delete(0, "end")
        self.gr_ent.delete(0, "end")
        self.search_ent.delete(0, "end")
        
        # Reset Image
        self.photo_path = None
        self.photo_box.configure(image="", text="No Photo")
        
        # Reset Stats
        self.stats.configure(text="Total Credits: 0  |  SGPA: 0.00")
        
        # Reload the blank configuration grid
        self.load_config()

    def upload(self):
        f = filedialog.askopenfilename()
        if f: 
            self.photo_path = f
            img = Image.open(f)
            ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(110, 130))
            self.photo_box.configure(text="", image=ctk_img)

    def search(self):
        gr = self.search_ent.get().strip()
        sem = self.sem_combo.get().replace(" ", "_")
        
        if not gr:
            messagebox.showwarning("Input Required", "Please enter a GR Number to search.")
            return

        try:
            # Fetch from Firebase
            r = requests.get(f"{config.FIREBASE_URL}/students/{sem}/{gr}.json").json()
            
            if r:
                # 1. Load Basic Info
                self.name_ent.delete(0, "end")
                self.name_ent.insert(0, r.get("Name", ""))
                
                self.gr_ent.delete(0, "end")
                self.gr_ent.insert(0, str(r.get("GR No", gr)))

                # 2. Load Image (if available)
                if "PhotoStr" in r and r["PhotoStr"]:
                    try:
                        img_data = base64.b64decode(r["PhotoStr"])
                        temp_img_path = "temp_search.jpg"
                        with open(temp_img_path, "wb") as f:
                            f.write(img_data)
                            
                        img = Image.open(temp_img_path)
                        ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(110, 130))
                        self.photo_box.configure(text="", image=ctk_img)
                        self.photo_path = temp_img_path
                    except Exception as e:
                        print(f"Failed to load image: {e}")
                else:
                    self.photo_box.configure(image="", text="No Photo")

                # 3. Load Marks into the Grid
                if "Subjects" in r:
                    stored_subjects = r["Subjects"]
                    for idx, row_data in enumerate(self.rows):
                        subj_name = row_data["struct"]["name"]
                        entries = row_data["ent"]
                        
                        # Find matching subject in the database response
                        # Assuming stored_subjects is a list of dictionaries
                        for stored_subj in stored_subjects:
                            if stored_subj.get("Name") == subj_name:
                                # Enable entries to insert data
                                for e in entries:
                                    e.configure(state="normal")
                                
                                # Clear existing and insert fetched marks (Indices: 2=TH, 3=IA, 4=TW, 5=OP)
                                entries[2].delete(0, "end"); entries[2].insert(0, str(stored_subj.get("TH", 0)))
                                entries[3].delete(0, "end"); entries[3].insert(0, str(stored_subj.get("IA", 0)))
                                entries[4].delete(0, "end"); entries[4].insert(0, str(stored_subj.get("TW", 0)))
                                entries[5].delete(0, "end"); entries[5].insert(0, str(stored_subj.get("OP", 0)))
                                
                                # Trigger calculation to update totals and grades
                                self.calc(idx)
                                break
                                
                messagebox.showinfo("Success", "Student record and marks loaded.")
            else:
                messagebox.showwarning("Not Found", "No student found with this GR Number.")
        except Exception as e:
            messagebox.showerror("Network Error", f"Failed to retrieve data: {e}")

    def delete_rec(self):
        if messagebox.askyesno("Delete", "Delete this record?"):
            requests.delete(f"{config.FIREBASE_URL}/students/{self.sem_combo.get().replace(' ','_')}/{self.gr_ent.get()}.json")
            self.reset()

    def save_pdf(self):
        sem = self.sem_combo.get().replace(" ", "_")
        name = self.name_ent.get().strip()
        gr = self.gr_ent.get().strip()
        
        if not name or not gr:
            messagebox.showwarning("Missing Info", "Student Name and GR Number are required.")
            return
            
        subjects_data = []
        for row in self.rows:
            ent = row["ent"]
            struct = row["struct"]
            try:
                subj_info = {
                    "Name": struct["name"],
                    "Credits": int(ent[1].get() or 0),
                    "TH": int(ent[2].get() or 0),
                    "IA": int(ent[3].get() or 0),
                    "TW": int(ent[4].get() or 0),
                    "OP": int(ent[5].get() or 0),
                    "Total": int(ent[6].get() or 0),
                    "Grade": int(ent[8].get() or 0),
                    "CG": int(ent[9].get() or 0),
                    "Status": ent[10].get()
                }
                subjects_data.append(subj_info)
            except Exception:
                pass
                
        # Calculate overall stats
        total_cg = sum(s["CG"] for s in subjects_data)
        total_cr = sum(s["Credits"] for s in subjects_data)
        sgpa = round(total_cg / total_cr, 2) if total_cr > 0 else 0.0
        
        status = "PASS" if all(s["Status"] == "PASS" for s in subjects_data) else "FAIL"
        
        # Build database payload
        payload = {
            "Name": name,
            "GR No": gr,
            "SGPA": str(sgpa),
            "Status": status,
            "Teacher_ID": "IT_Faculty",
            "Subjects": subjects_data
        }
        
        # Encode and attach photo if uploaded
        if self.photo_path and os.path.exists(self.photo_path):
            with open(self.photo_path, "rb") as img_file:
                payload["PhotoStr"] = base64.b64encode(img_file.read()).decode('utf-8')
                
        try:
            # Save to Firebase
            requests.put(f"{config.FIREBASE_URL}/students/{sem}/{gr}.json", json=payload)
            # --- NEW: SECURITY AUDIT LOG ---
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            log_entry = {
                "timestamp": timestamp,
                "user": self.username,
                "action": "UPDATE_MARKS",
                "gr_no": gr,
                "semester": sem
            }
            # Use .post() instead of .put() to generate a unique ID for every log entry
            requests.post(f"{config.FIREBASE_URL}/logs.json", json=log_entry)
            messagebox.showinfo("Success", "Data saved to database successfully!")
            
            # Trigger PDF Generation in main.py
            self.controller.generate_single_result(name, gr, "Information Technology", subjects_data, self.photo_path)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save data: {e}")