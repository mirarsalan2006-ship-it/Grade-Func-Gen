import customtkinter as ctk
from tkinter import messagebox
from PIL import Image
import sys
import os
import config

class VideoIntroWindow(ctk.CTkToplevel):
    def __init__(self, parent, video_path, on_complete):
        super().__init__(parent)
        self.on_complete = on_complete
        self.title("")
        self.attributes('-fullscreen', True)
        self.configure(fg_color="black")
        
        self.video_label = ctk.CTkLabel(self, text="", fg_color="black")
        self.video_label.pack(expand=True, fill="both")
        
        ctk.CTkButton(self, text="SKIP ⏭", command=self.stop_and_exit, 
                      fg_color="black", text_color="white", hover_color="#333", width=100,
                      font=("Roboto", 12, "bold")).place(relx=0.9, rely=0.95, anchor="se")

        if 'cv2' in sys.modules:
            try:
                self.cap = cv2.VideoCapture(video_path)
                if not self.cap.isOpened(): 
                    self.stop_and_exit(); return
                self.play_video()
            except: self.after(1000, self.stop_and_exit)
        else: self.after(1000, self.stop_and_exit)

    def play_video(self):
        import cv2
        ret, frame = self.cap.read()
        if ret:
            screen_h = self.winfo_screenheight()
            new_h = screen_h
            new_w = int(new_h * (16/9))
            frame = cv2.resize(frame, (new_w, new_h))
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame)
            ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(new_w, new_h))
            self.video_label.configure(image=ctk_img)
            self.video_label.image = ctk_img
            self.after(25, self.play_video)
        else: self.stop_and_exit()

    def stop_and_exit(self):
        try: self.cap.release()
        except: pass
        self.attributes('-topmost', True)
        self.on_complete()
        self.fade_out()

    def fade_out(self):
        current_alpha = self.attributes("-alpha")
        if current_alpha > 0.05:
            current_alpha -= 0.05
            self.attributes("-alpha", current_alpha)
            self.after(20, self.fade_out)
        else:
            self.destroy()

class LoginWindow(ctk.CTkToplevel):
    def __init__(self, parent, on_success):
        super().__init__(parent)
        self.on_success = on_success
        self.title("Login")
        self.attributes('-fullscreen', True)
        
        self.update_idletasks()
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # LEFT SIDE (Blue Brand Area)
        left_panel = ctk.CTkFrame(self, fg_color=config.C_PRIMARY, corner_radius=0)
        left_panel.grid(row=0, column=0, sticky="nsew")
        
        # --- LOGO REPLACEMENT LOGIC ---
        try:
            # Load and resize logo.png
            if os.path.exists(config.LOGO_FILE):
                pil_img = Image.open(config.LOGO_FILE)
                # Resize to a good size for fullscreen (e.g., 200x200)
                logo_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(250, 250))
                ctk.CTkLabel(left_panel, text="", image=logo_img).place(relx=0.5, rely=0.4, anchor="center")
            else:
                # Fallback if file missing
                ctk.CTkLabel(left_panel, text="🎓", font=("Segoe UI Emoji", 140)).place(relx=0.5, rely=0.4, anchor="center")
        except Exception:
             ctk.CTkLabel(left_panel, text="🎓", font=("Segoe UI Emoji", 140)).place(relx=0.5, rely=0.4, anchor="center")

        ctk.CTkLabel(left_panel, text="GRADE FUNC GEN", font=("Roboto", 36, "bold"), text_color="white").place(relx=0.5, rely=0.60, anchor="center")
        ctk.CTkLabel(left_panel, text="Academic Management System", font=("Roboto", 18), text_color="#e0e7ff").place(relx=0.5, rely=0.65, anchor="center")

        # RIGHT SIDE (White Form Area)
        right_panel = ctk.CTkFrame(self, fg_color="white", corner_radius=0)
        right_panel.grid(row=0, column=1, sticky="nsew")
        
        # Close Button
        ctk.CTkButton(right_panel, text="✕", width=50, height=50, fg_color="transparent", text_color="black", 
                      hover_color="#fee2e2", font=("Arial", 24), command=self.master.destroy).place(relx=0.96, rely=0.04, anchor="center")
        
        form = ctk.CTkFrame(right_panel, fg_color="transparent")
        form.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.6)
        
        ctk.CTkLabel(form, text="Welcome Back", font=("Roboto", 32, "bold"), text_color=config.C_TEXT_MAIN).pack(anchor="w", pady=(0, 10))
        ctk.CTkLabel(form, text="Please enter your details.", font=("Roboto", 14), text_color=config.C_TEXT_SUB).pack(anchor="w", pady=(0, 40))
        
        self.user = ctk.CTkEntry(form, placeholder_text="Username", height=50, border_color=config.C_BORDER, fg_color="#f8fafc", text_color="black", font=("Roboto", 14))
        self.user.pack(fill="x", pady=15)
        
        # --- NEW: Password Frame (Entry + Toggle Button) ---
        pwd_frame = ctk.CTkFrame(form, fg_color="transparent")
        pwd_frame.pack(fill="x", pady=15)
        pwd_frame.grid_columnconfigure(0, weight=1) # Let the text entry stretch
        
        self.pwd = ctk.CTkEntry(pwd_frame, placeholder_text="Password", show="•", height=50, border_color=config.C_BORDER, fg_color="#f8fafc", text_color="black", font=("Roboto", 14))
        self.pwd.grid(row=0, column=0, sticky="ew")
        
        # The eye button
        self.toggle_btn = ctk.CTkButton(pwd_frame, text="👁️", width=50, height=50, fg_color="#f8fafc", hover_color="#e2e8f0", border_color=config.C_BORDER, border_width=1, text_color="black", font=("Segoe UI Emoji", 16), command=self.toggle_password)
        self.toggle_btn.grid(row=0, column=1, padx=(5, 0))
        # ---------------------------------------------------
        
        ctk.CTkButton(form, text="Sign In", command=self.attempt_login, height=50, font=("Roboto", 14, "bold"), fg_color=config.C_PRIMARY, hover_color=config.C_PRIMARY_HOVER).pack(fill="x", pady=30)
        
        self.bind('<Return>', lambda e: self.attempt_login())

    def attempt_login(self):
        u = self.user.get().strip()
        p = self.pwd.get().strip()
        users = { "hod_it": "hod_it", "exam_cell": "exam_admin", "prof_sonali": "sonali_it", 
                  "prof_twinkle": "twinkle_it", "prof_simran": "simran_it", "prof_swarang": "swarang_it" }
        if u in users and users[u] == p:
            self.destroy(); self.on_success(u)
        else: messagebox.showerror("Error", "Invalid Credentials")

    def toggle_password(self):
        # If it's currently hidden, reveal it
        if self.pwd.cget("show") == "•":
            self.pwd.configure(show="")
            self.toggle_btn.configure(text="🙈") # Monkey covering eyes
        # If it's currently visible, hide it
        else:
            self.pwd.configure(show="•")
            self.toggle_btn.configure(text="👁️") # Open eye