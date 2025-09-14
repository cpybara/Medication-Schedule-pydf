from reportlab.lib.pagesizes import A4
from reportlab.platypus import Table, TableStyle, Paragraph, BaseDocTemplate, PageTemplate, Frame
from reportlab.platypus import Flowable
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# Register DejaVu Sans
pdfmetrics.registerFont(TTFont('DejaVuSans', '/home/nova/.local/share/fonts/truetype/dejavu/DejaVuSans.ttf'))

# PDF setup
pdf_file = "medication_schedule.pdf"
page_width, page_height = A4  # portrait canvas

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

# Table data
col_widths = [80, 170, 135] + [21] * 7
data = [
    ['Time', 'Medications', 'Dosage/Instructions', 'Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa', 'Su'],
    ['6:00 AM', P('Tab Syndopa Plus 125mg'), P('First dose'), *['☐']*7],
    ['8:00 AM', P('Tab Pantocid-DSR'), P('Before Breakfast\nOnce daily'), *['☐']*7],
    ['10:00 AM', P('Tab Rosuvas-Gold\nTab Ceftum 500mg\nTab Amlong 5mg\nTab Telma 40mg\n<br/>Tab Shelcal Neu\nNebulization with Duolin + Budecort'), P('After breakfast'), *['']*7],
    ['12:00 PM', P('Tab Syndopa Plus 125mg'), P('Second dose'), *['☐']*7],
    ['5:00 PM', P('Tab Syndopa Plus 125mg\nNebulization with Duolin + Budecort'), P('Third dose'), *['']*7],
    ['10:00 PM', P('Tab Ceftum 500mg\nTab Telma 40mg\nTab Syndopa Plus 125mg'), P('After dinner\n<br/>Final dose'), *['']*7],
    [P('At Bedtime (HS/SOS)'), P('Syp Looz 20ml'), P('As needed'), *['☐']*7]
]

checkbox_10am = '\n'.join(['☐'] * 6)
checkbox_10pm = '\n'.join(['☐'] * 3)
checkbox_05pm = '\n'.join(['☐'] * 2)
for col in range(3, 10):
    data[3][col] = checkbox_10am
    data[6][col] = checkbox_10pm
    data[5][col] = checkbox_05pm
# Create the table
table = Table(data, colWidths=col_widths, repeatRows=1)
table.setStyle(TableStyle([
    ('FONTNAME', (0, 0), (-1, -1), 'DejaVuSans'),
    ('FONTSIZE', (0, 0), (-1, -1), 8),
    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ('ALIGN', (3, 1), (-1, -1), 'CENTER'),
    ('GRID', (0, 0), (-1, -1), 0.25, colors.black),
    ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
]))

# Rotated and scaled table flowable
class RotatedScaledTable(Flowable):
    def __init__(self, table, page_width, page_height):
        Flowable.__init__(self)
        self.table = table
        self.pw = page_width
        self.ph = page_height

    def wrap(self, availWidth, availHeight):
        self.width, self.height = self.table.wrap(availHeight, availWidth)
        return self.ph, self.pw  # rotated

    def draw(self):
        self.canv.saveState()

        # Get original dimensions
        table_width, table_height = self.table.wrap(0, 0)

        # Calculate scaling factors to fit the table to page height and width (rotated)
        scale_x = self.pw / table_height
        scale_y = self.ph / table_width
        scale = min(scale_x, scale_y)

        # Apply transformations: rotate, scale, translate
        self.canv.translate(0, self.pw)
        self.canv.rotate(-90)
        self.canv.scale(scale, scale)

        # Draw the table at (0,0) in rotated & scaled space
        self.table.drawOn(self.canv, 0, 0)

        self.canv.restoreState()

# Setup dummy frame and document
dummy_frame = Frame(0, 0, page_width, page_height, leftPadding=0, bottomPadding=0, rightPadding=0, topPadding=0)
doc = BaseDocTemplate(pdf_file, pagesize=A4)
doc.addPageTemplates([PageTemplate(id='rotated_scaled', frames=[dummy_frame])])

# Build PDF
doc.build([RotatedScaledTable(table, page_width, page_height)])
print(f"✅ Full-page rotated+scaled PDF saved as '{pdf_file}'")

