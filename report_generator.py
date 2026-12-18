from fpdf import FPDF
from datetime import datetime

class PDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 12)
        self.cell(200, 10, 'Web Vulnerability Scan Report', ln=True, align='C')
        self.set_font('Arial', '', 10)
        self.cell(200, 10, datetime.now().strftime("%d %b %Y %I:%M %p"), ln=True, align='C')
        self.ln(5)

    def chapter_title(self, title):
        self.set_font('Arial', 'B', 12)
        self.cell(0, 10, title, ln=True)
        self.ln(5)

    def chapter_body(self, body):
        self.set_font('Arial', '', 12)
        self.multi_cell(0, 10, body)
        self.ln()

    def add_scan_results(self, findings):
        for finding in findings:
            self.chapter_title(f"URL: {finding['url']}")
            body = ""
            body += f"SQLi: {'Vulnerable' if finding['sqli'] else 'Safe'}\n"
            body += f"XSS: {'Vulnerable' if finding['xss'] else 'Safe'}\n"
            body += f"AI Predicted Vulnerable: {'Risky' if finding['ai_predicted_vulnerable'] else 'Safe'}\n"
            body += f"CSRF: {'Missing' if not finding['csrf'] else 'Present'}\n"
            body += f"Clickjack: {'Not Protected' if not finding['clickjack'] else 'Protected'}\n"
            self.chapter_body(body)

# Function to create and save the PDF report
def generate_pdf_report(findings, output_path="vulnerability_report.pdf"):
    pdf = PDF()
    pdf.add_page()
    pdf.add_scan_results(findings)
    pdf.output(output_path)
    print(f"✅ PDF report saved as {output_path}")
