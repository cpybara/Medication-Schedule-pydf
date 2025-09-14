from reportlab.lib.pagesizes import A4
from reportlab.platypus import Table, TableStyle, Paragraph, SimpleDocTemplate
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# Register DejaVu Sans
pdfmetrics.registerFont(TTFont('DejaVuSans', '/home/nova/.local/share/fonts/truetype/dejavu/DejaVuSans.ttf'))

# PDF setup
pdf_file = "medication_schedule_vert.pdf"
doc = SimpleDocTemplate(
    pdf_file,
    pagesize=A4,
    rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30
)

# Styles
styles = getSampleStyleSheet()
styleN = ParagraphStyle(
    name='Normal_DejaVu',
    fontName='DejaVuSans',
    fontSize=8,
    leading=10
)

def P(text):
    return Paragraph(text.replace('\n', '<br/>'), styleN)

# Full page width = 595pt, usable area ≈ 535pt after margins
# Allocate widths: Time (80) + Meds (170) + Instructions (135) + 7xDays (21 each = 147)
col_widths = [80, 170, 135] + [21] * 7

data = [
    ['Time', 'Medications', 'Dosage/Instructions', 'Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa', 'Su'],
    ['6:00 AM', P('Tab Syndopa Plus 125mg'), P('First dose'), *['☐']*7],
    ['8:00 AM', P('Tab Pantocid-DSR'), P('Before Breakfast – Once daily'), *['☐']*7],
    ['10:00 AM', P('Tab Rosuvas-Gold\nTab Ceftum 500mg\nTab Amlong 5mg\nTab Telma 40mg\n<br/>Tab Shelcal Neu\nNebulization with Duolin + Budecort'), P('After breakfast\nSecond dose'), *['']*7],
    ['12:00 PM', P('Tab Syndopa Plus 125mg'), P('Third dose'), *['☐']*7],
    ['5:00 PM', P('Tab Syndopa Plus 125mg'), P('Fourth dose'), *['☐']*7],
    ['10:00 PM', P('Tab Ceftum 500mg\nTab Telma 40mg\nNebulization with Duolin + Budecort\n<br/>Tab Syndopa Plus 125mg'), P('After dinner\nFinal dose'), *['']*7],
    [P('At Bedtime (HS/SOS)'), P('Syp Looz 20ml'), P('As needed'), *['☐']*7]
]


# Add per-medication checkboxes under each day column
checkbox_10am = '\n'.join(['☐'] * 6)   # 6 meds at 10:00 AM
checkbox_10pm = '\n'.join(['☐'] * 4)   # 4 meds at 10:00 PM

for col in range(3, 10):  # columns Mo (3) to Su (9)
    data[3][col] = checkbox_10am       # 10:00 AM row
    data[6][col] = checkbox_10pm       # 10:00 PM row

table = Table(data, colWidths=col_widths, repeatRows=1)
table.setStyle(TableStyle([
    ('FONTNAME', (0, 0), (-1, -1), 'DejaVuSans'),
    ('FONTSIZE', (0, 0), (-1, -1), 8),
    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ('ALIGN', (3, 1), (-1, -1), 'CENTER'),
    ('GRID', (0, 0), (-1, -1), 0.25, colors.black),
    ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
]))

doc.build([table])
print(f"✅ PDF saved as '{pdf_file}'")

