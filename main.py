import customtkinter as ctk
import os
import base64
import config
from supporting_windows import LoginWindow
from exam_cell import ExamCellDashboard
from teacher_portal import TeacherPortal
from hod_dashboard import HODDashboard

# --- APP CONFIG ---
ctk.set_appearance_mode(config.THEME_MODE)
ctk.set_default_color_theme(config.COLOR_THEME)

# --- PDF LIBS ---
try:
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    from reportlab.lib import colors
    from reportlab.platypus import Table, TableStyle
except ImportError: pass 

class GradeFuncGen(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.withdraw()
        self.current_section = None
        
        # Boot straight to the login screen
        self.show_login()

    def show_login(self):
        self.withdraw()
        if self.current_section: self.current_section.destroy()
        LoginWindow(self, self.launch_app)

    def launch_app(self, username):
        self.deiconify()
        self.state('zoomed')
        self.title(f"{config.APP_NAME} - {username.upper()}")
        
        if self.current_section: self.current_section.destroy()
        
        if username == "hod_it": self.current_section = HODDashboard(self, self)
        elif username == "exam_cell": self.current_section = ExamCellDashboard(self, self)
        # --- MODIFIED LINE BELOW ---
        else: self.current_section = TeacherPortal(self, self, username) 
        
        self.current_section.pack(fill="both", expand=True)

    def logout(self):
        self.show_login()

    def generate_batch_results(self, semester_name, students_dict):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        results_dir = os.path.join(base_dir, "Results")
        
        if not os.path.exists(results_dir):
            os.makedirs(results_dir)
            
        pdf_path = os.path.join(results_dir, f"{semester_name}_Master_Batch.pdf")
        
        c = canvas.Canvas(pdf_path, pagesize=A4)
        width, height = A4
        
        for gr_no, data in students_dict.items():
            name = data.get("Name", "Unknown")
            subjects = data.get("Subjects", [])
            
            # --- HEADER ---
            c.setFillColorRGB(0.14, 0.38, 0.92) 
            c.rect(0, height - 100, width, 100, fill=1, stroke=0)
            
            c.setFillColorRGB(1, 1, 1)
            c.setFont("Helvetica-Bold", 24)
            c.drawCentredString(width / 2, height - 45, "THEEM COLLEGE OF ENGINEERING")
            
            c.setFont("Helvetica", 14)
            c.drawCentredString(width / 2, height - 70, "Department of Information Technology")
            
            # --- STUDENT DETAILS ---
            c.setFillColorRGB(0, 0, 0)
            c.setFont("Helvetica-Bold", 12)
            c.drawString(50, height - 140, f"Student Name: {name.upper()}")
            c.drawString(50, height - 160, f"GR Number: {gr_no}")
            
            # --- DRAW STUDENT IMAGE ---
            photo_str = data.get("PhotoStr")
            if photo_str:
                try:
                    # Decoding the text back into an image file
                    img_data = base64.b64decode(photo_str)
                    temp_img_path = os.path.join(base_dir, f"temp_batch_{gr_no}.jpg")
                    
                    # Creating a temporary file to draw from
                    with open(temp_img_path, "wb") as f:
                        f.write(img_data)
                    
                    # Drawing it on the PDF
                    c.drawImage(temp_img_path, width - 130, height - 190, width=80, height=80)
                    
                    # Cleaning up: Delete the temporary file so we don't leave a mess
                    os.remove(temp_img_path)
                except Exception as e:
                    print(f"Could not load image for {gr_no}: {e}")
            
            # --- MARKS TABLE ---
            table_data = [["SUBJECT", "CR", "TH", "IA", "TW", "OP", "TOTAL", "GRADE", "STATUS"]]
            total_cr = 0
            total_cg = 0
            
            stored_sgpa = data.get("SGPA", "0.0")
            overall_status = data.get("Status", "PENDING")
            
            for sub in subjects:
                table_data.append([
                    sub.get("Name", ""),
                    str(sub.get("Credits", 0)),
                    str(sub.get("TH", 0)),
                    str(sub.get("IA", 0)),
                    str(sub.get("TW", 0)),
                    str(sub.get("OP", 0)),
                    str(sub.get("Total", 0)),
                    str(sub.get("Grade", 0)),
                    sub.get("Status", "")
                ])
                total_cr += int(sub.get("Credits", 0))
                total_cg += int(sub.get("CG", 0))
                
            if total_cr > 0:
                sgpa = str(round(total_cg / total_cr, 2))
                overall_status = "PASS" if all(sub.get("Status") == "PASS" for sub in subjects) else "FAIL"
            else:
                sgpa = str(stored_sgpa)
                table_data.append(["No marks found in database", "-", "-", "-", "-", "-", "-", "-", "-"])
            
            # Table Styling
            table = Table(table_data, colWidths=[140, 40, 40, 40, 40, 40, 50, 50, 60])
            style = TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor(config.C_PRIMARY)),
                ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('FONTSIZE', (0,0), (-1,0), 10),
                ('BACKGROUND', (0,1), (-1,-1), colors.HexColor(config.C_BG_CARD)),
                ('TEXTCOLOR', (0,1), (-1,-1), colors.black), 
                ('FONTNAME', (0,1), (-1,-1), 'Helvetica'),
                ('FONTSIZE', (0,1), (-1,-1), 10),
                ('ALIGN', (0,0), (-1,-1), 'CENTER'),
                ('ALIGN', (0,1), (0,-1), 'LEFT'), 
                ('GRID', (0,0), (-1,-1), 1, colors.HexColor(config.C_BORDER)),
                ('BOTTOMPADDING', (0,0), (-1,0), 10),
            ])
            table.setStyle(style)
            table.wrapOn(c, width, height)
            table.drawOn(c, 40, height - 240 - (len(table_data)*20))
            
            # --- FOOTER STATS ---
            y_pos = height - 280 - (len(table_data)*20)
            
            c.setFillColorRGB(0, 0, 0) 
            c.setFont("Helvetica-Bold", 14)
            c.drawString(50, y_pos, f"Total Credits: {total_cr if total_cr > 0 else '-'}")
            
            # Hiding the SGPA if the overall status is FAIL
            display_sgpa = str(sgpa) if overall_status == "PASS" else "--"
            c.drawString(200, y_pos, f"SGPA: {display_sgpa}")
            
            status_color = colors.green if overall_status == "PASS" else colors.red
            c.setFillColor(status_color)
            c.drawString(400, y_pos, f"RESULT: {overall_status}")
            
            c.showPage()  
            
        c.save()
        
        try: 
            os.startfile(pdf_path)
            print(f"Successfully generated and opened: {pdf_path}")
        except Exception as e:
            print(f"File saved to {pdf_path}, but could not auto-open: {e}")

    def generate_single_result(self, name, gr_no, branch, subjects, photo_path=None):
        if not os.path.exists("Results"):
            os.makedirs("Results")
            
        pdf_path = f"Results/{gr_no}_{name.replace(' ', '_')}_GradeCard.pdf"
        
        c = canvas.Canvas(pdf_path, pagesize=A4)
        width, height = A4
        
        # --- HEADER ---
        c.setFillColorRGB(0.14, 0.38, 0.92) # Theme Blue
        c.rect(0, height - 100, width, 100, fill=1, stroke=0)
        
        c.setFillColorRGB(1, 1, 1)
        c.setFont("Helvetica-Bold", 24)
        c.drawCentredString(width / 2, height - 45, "THEEM COLLEGE OF ENGINEERING")
        
        c.setFont("Helvetica", 14)
        c.drawCentredString(width / 2, height - 70, f"Department of {branch}")
        
        # --- STUDENT DETAILS ---
        c.setFillColorRGB(0, 0, 0)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, height - 140, f"Student Name: {name.upper()}")
        c.drawString(50, height - 160, f"GR Number: {gr_no}")
        
        # Drawing Student Image if available
        if photo_path and os.path.exists(photo_path):
            try:
                c.drawImage(photo_path, width - 130, height - 190, width=80, height=80)
            except: pass
            
        # --- MARKS TABLE ---
        data = [["SUBJECT", "CR", "TH", "IA", "TW", "OP", "TOTAL", "GRADE", "STATUS"]]
        total_cr = 0
        total_cg = 0
        
        for sub in subjects:
            data.append([
                sub.get("Name", ""),
                str(sub.get("Credits", 0)),
                str(sub.get("TH", 0)),
                str(sub.get("IA", 0)),
                str(sub.get("TW", 0)),
                str(sub.get("OP", 0)),
                str(sub.get("Total", 0)),
                str(sub.get("Grade", 0)),
                sub.get("Status", "")
            ])
            total_cr += sub.get("Credits", 0)
            total_cg += sub.get("CG", 0)
            
        sgpa = round(total_cg / total_cr, 2) if total_cr > 0 else 0.0
        overall_status = "PASS" if all(sub.get("Status") == "PASS" for sub in subjects) else "FAIL"
        
        # Table Styling
        table = Table(data, colWidths=[140, 40, 40, 40, 40, 40, 50, 50, 60])
        style = TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor(config.C_PRIMARY)),
            ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,0), 10),
            ('BOTTOMPADDING', (0,0), (-1,0), 10),
            ('BACKGROUND', (0,1), (-1,-1), colors.HexColor(config.C_BG_CARD)),
            ('GRID', (0,0), (-1,-1), 1, colors.HexColor(config.C_BORDER)),
            ('ALIGN', (0,1), (0,-1), 'LEFT'), # Left align subject names
        ])
        table.setStyle(style)
        
        table.wrapOn(c, width, height)
        table.drawOn(c, 40, height - 240 - (len(data)*20))
        
        # --- FOOTER STATS ---
        y_pos = height - 280 - (len(data)*20)
        c.setFont("Helvetica-Bold", 14)
        c.drawString(50, y_pos, f"Total Credits: {total_cr}")
        
        # Hide the SGPA if the overall status is FAIL
        display_sgpa = str(sgpa) if overall_status == "PASS" else "--"
        c.drawString(200, y_pos, f"SGPA: {display_sgpa}")
        
        status_color = colors.green if overall_status == "PASS" else colors.red
        c.setFillColor(status_color)
        c.drawString(400, y_pos, f"RESULT: {overall_status}")
        
        c.save()
        
        # Automatically opening the generated PDF
        try: os.startfile(pdf_path)
        except: pass

if __name__ == "__main__":
    app = GradeFuncGen()
    app.mainloop()