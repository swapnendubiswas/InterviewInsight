from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from io import BytesIO
import base64

def generate_pdf(student_name, interviews, graph_base64):
    buffer = BytesIO()

    # Create PDF doc
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    elements = []

    styles = getSampleStyleSheet()
    title = styles['Heading1']
    text = styles['BodyText']

    # Title
    elements.append(Paragraph(f"Interview Performance Report", title))
    elements.append(Spacer(1, 12))

    # Student info
    elements.append(Paragraph(f"<b>Student Name:</b> {student_name}", text))
    elements.append(Spacer(1, 12))

    # Interview summary list
    elements.append(Paragraph("<b>Interview Records:</b>", text))
    elements.append(Spacer(1, 10))

    for i in interviews:
        score = i.scores[0].final_score if i.scores else "Not Added"
        line = f"Date: {i.date} &nbsp;&nbsp;|&nbsp;&nbsp; Remarks: {i.remarks} &nbsp;&nbsp;|&nbsp;&nbsp; Score: {score}"
        elements.append(Paragraph(line, text))
        elements.append(Spacer(1, 6))

    # Add graph image
    elements.append(Spacer(1, 20))
    elements.append(Paragraph("<b>Performance Trend:</b>", text))

    img_data = base64.b64decode(graph_base64)
    img_buffer = BytesIO(img_data)

    elements.append(Image(img_buffer, width=6*inch, height=3*inch))

    # Build PDF
    doc.build(elements)

    buffer.seek(0)
    return buffer
