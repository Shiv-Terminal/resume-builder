from fastapi import FastAPI
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel
from fpdf import FPDF
import os

app = FastAPI()

# 1. Define the data structure (Unchanged)
class ResumeData(BaseModel):
    name: str = ""
    address: str = ""
    email: str = ""
    phone: str = ""
    applied_post: str = ""
    objective: str = ""
    education: list[str] = []
    experience: list[str] = []
    skills: list[str] = []
    strengths: list[str] = []
    father_name: str = ""
    dob: str = ""
    nationality: str = ""
    marital_status: str = ""
    religion: str = ""
    languages: str = ""
    permanent_address: str = ""
    place: str = ""

# 2. Serve the HTML Form (Unchanged)
@app.get("/", response_class=HTMLResponse)
async def read_root():
    with open("index.html", "r") as f:
        return f.read()

# 3. UPGRADED PDF Class for Professional Styling
class ResumePDF(FPDF):
    def add_section_title(self, title):
        self.ln(6) # Add breathing room before new sections
        self.set_font("helvetica", "B", 12)
        self.set_text_color(41, 128, 185)  # Professional Corporate Blue
        self.cell(0, 8, title.upper(), ln=True)
        
        # Draw a sleek line under the title
        x = self.get_x()
        y = self.get_y()
        self.set_draw_color(41, 128, 185) # Match line color to text
        self.set_line_width(0.5)
        self.line(x, y, x + 180, y) # Draw across the page
        self.ln(4) # Space after line
        
        self.set_text_color(50, 50, 50) # Reset text to dark grey (softer than pure black)
        self.set_font("helvetica", "", 11)

    def add_bullet_point(self, text, is_numbered=False, index=1):
        bullet = f"{index}." if is_numbered else "-"
        self.set_font("helvetica", "B", 11)
        self.set_text_color(41, 128, 185) # Blue bullets
        self.cell(7, 6, bullet, ln=0)
        
        self.set_font("helvetica", "", 11)
        self.set_text_color(50, 50, 50) # Dark grey text
        self.multi_cell(0, 6, text)
        self.ln(1)

# 4. The API Endpoint
@app.post("/generate-pdf")
async def generate_pdf(data: ResumeData):
    pdf = ResumePDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    
    # --- PAGE 1: HEADER DESIGN ---
    # Name (Massive & Centered)
    pdf.set_font("helvetica", "B", 24)
    pdf.set_text_color(44, 62, 80) # Dark Slate
    pdf.cell(0, 10, data.name.upper(), ln=True, align="C")
    
    # "Curriculum Vitae" Subtitle
    pdf.set_font("helvetica", "", 10)
    pdf.set_text_color(127, 140, 141) # Light Grey
    pdf.cell(0, 5, "CURRICULUM VITAE", ln=True, align="C")
    pdf.ln(2)
    
    # Contact Info (Centered cleanly)
    pdf.set_font("helvetica", "", 10)
    pdf.set_text_color(50, 50, 50)
    contact_line = f"Mob: {data.phone}   |   Email: {data.email}"
    pdf.cell(0, 5, contact_line, ln=True, align="C")
    pdf.multi_cell(0, 5, f"Address: {data.address}", align="C")
    pdf.ln(6)
    
    # Applied Post Highlight Box
    pdf.set_fill_color(236, 240, 241) # Very light grey background box
    pdf.set_font("helvetica", "B", 11)
    pdf.cell(0, 8, f" APPLIED FOR THE POST OF: {data.applied_post.upper()} ", ln=True, align="C", fill=True)
    pdf.ln(2)
    
    # --- DYNAMIC CONTENT SECTIONS ---
    # Objective
    pdf.add_section_title("Objective")
    pdf.multi_cell(0, 6, data.objective)
    
    # Education
    pdf.add_section_title("Education Qualification")
    for edu in data.education:
        pdf.add_bullet_point(edu)
    
    # Experience
    pdf.add_section_title("Working Experience")
    for exp in data.experience:
        pdf.add_bullet_point(exp) # Changed to bullet points for cleaner look
    
    # Skills
    pdf.add_section_title("Computer Skills")
    for skill in data.skills:
        pdf.add_bullet_point(skill)
    
    # Strengths
    pdf.add_section_title("Personal Strength")
    for i, strength in enumerate(data.strengths, 1):
        pdf.add_bullet_point(strength, is_numbered=True, index=i)
    
    # --- PAGE 2: PERSONAL PROFILE ---
    pdf.add_page()
    pdf.add_section_title("Personal Profile")
    
    profile_data = [
        ("Father's Name", data.father_name.upper()),
        ("Date of Birth", data.dob),
        ("Nationality", data.nationality.upper()),
        ("Marital Status", data.marital_status.upper()),
        ("Religion", data.religion.upper()),
        ("Languages Known", data.languages.upper()),
    ]
    
    pdf.set_font("helvetica", "", 11)
    for label, value in profile_data:
        pdf.set_text_color(44, 62, 80) # Dark label
        pdf.cell(45, 8, label, ln=0)
        pdf.cell(5, 8, ":", ln=0)
        pdf.set_text_color(50, 50, 50) # Softer value
        pdf.cell(0, 8, value, ln=1)
        
    # Permanent Address handling
    pdf.set_text_color(44, 62, 80)
    pdf.cell(45, 8, "Permanent Address", ln=0)
    pdf.cell(5, 8, ":", ln=0)
    pdf.set_text_color(50, 50, 50)
    pdf.multi_cell(0, 8, data.permanent_address.upper())
    pdf.ln(15)
    
    # --- DECLARATION & SIGNATURE ---
    pdf.add_section_title("Declaration")
    pdf.multi_cell(0, 6, "I hereby declare that all the above-mentioned information is true to my best knowledge and belief.")
    pdf.ln(20)
    
    # Signatures layout
    pdf.set_font("helvetica", "B", 11)
    pdf.cell(90, 6, f"Place: {data.place}", ln=0)
    pdf.cell(0, 6, f"({data.name.upper()})", ln=1, align="R")
    
    pdf.set_font("helvetica", "", 11)
    pdf.cell(90, 6, "Date: ........................", ln=1)
    
    # Save & Return
    file_name = "generated_resume.pdf"
    pdf.output(file_name)
    
    return FileResponse(file_name, media_type="application/pdf", filename=f"{data.name.replace(' ', '_')}_Resume.pdf")