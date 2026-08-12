import os
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

def generate_pdf(filepath: str, title: str, lines: list):
    doc = SimpleDocTemplate(filepath, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        spaceAfter=12
    )
    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=11,
        leading=16,
        spaceAfter=8
    )

    story.append(Paragraph(title, title_style))
    story.append(Spacer(1, 10))

    for line in lines:
        story.append(Paragraph(line, body_style))

    doc.build(story)
    print(f"Generated PDF at: {filepath}")

if __name__ == "__main__":
    out_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 1. Particulate matter complaint PDF
    pdf1 = os.path.join(out_dir, "sample_particulate_complaint.pdf")
    lines1 = [
        "<b>Customer:</b> ABC Pharmaceuticals Ltd.",
        "<b>Customer Contact:</b> quality.assurance@abcpharma.com",
        "<b>Product:</b> Paracetamol Active Pharmaceutical Ingredient (API)",
        "<b>Product Type:</b> API",
        "<b>Batch Number:</b> PCM-2026-081",
        "<b>Manufacturing Date:</b> 2025-11-15",
        "<b>Complaint Received Date:</b> 2026-08-10",
        "<b>Quantity Received:</b> 5000 kg",
        "<b>Affected Quantity:</b> 500 kg",
        "<b>Defect Category:</b> Particulate / Physical Contamination",
        "<b>Complaint Description:</b> Visible black particulate matter observed during incoming quality control sampling of drum #14 and drum #15. Material quarantined immediately at receiving bay.",
        "<b>Requested Action:</b> Immediate investigation, root cause analysis (RCA), and replacement of affected drums."
    ]
    generate_pdf(pdf1, "PHARMACEUTICAL CUSTOMER COMPLAINT FORM", lines1)

    # 2. Packaging damage complaint PDF
    pdf2 = os.path.join(out_dir, "sample_packaging_complaint.pdf")
    lines2 = [
        "<b>Customer:</b> Zenith Healthcare Ltd.",
        "<b>Customer Contact:</b> complaint.dept@zenithhealth.com",
        "<b>Product:</b> Amoxicillin Trihydrate Capsules 500mg (Finished Dosage Form)",
        "<b>Product Type:</b> Finished Dosage Form (FDF)",
        "<b>Batch Number:</b> AMX-2026-042",
        "<b>Manufacturing Date:</b> 2026-01-20",
        "<b>Complaint Received Date:</b> 2026-08-11",
        "<b>Quantity Received:</b> 10000 boxes",
        "<b>Affected Quantity:</b> 450 boxes",
        "<b>Defect Category:</b> Packaging / Physical Damage",
        "<b>Complaint Description:</b> Outer shipper cartons arrived with severe crushing and broken tamper-evident seals on pallet #3 upon truck discharge.",
        "<b>Requested Action:</b> Issue Return Merchandise Authorization (RMA) and credit note."
    ]
    generate_pdf(pdf2, "PHARMACEUTICAL CUSTOMER COMPLAINT FORM", lines2)
