from reportlab.lib.pagesizes import A4
from reportlab.platypus import Table, TableStyle, Paragraph, BaseDocTemplate, PageTemplate, Frame
from reportlab.platypus import Flowable
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# Register Bengali-compatible font
pdfmetrics.registerFont(TTFont('NotoSansBengali', '/home/nova/.local/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf'))

# PDF setup
pdf_file = "medication_schedule_bn_mixed.pdf"
page_width, page_height = A4

# Styles
styles = getSampleStyleSheet()
style_bn = ParagraphStyle(
    name='BengaliMixed',
    fontName='NotoSansBengali',
    fontSize=8,
    leading=10
)

def P_bn(text):
    return Paragraph(text.replace('\n', '<br/>'), style_bn)

# Wider weekday columns + abbreviated day names
col_widths = [80, 170, 135] + [25] * 7

data = [
    ['সময়', 'ঔষধ', 'মাত্রা/নির্দেশনা', 'সো', 'মং', 'বু', 'বৃ', 'শু', 'শনি', 'রবি'],
    ['৬:০০ সকাল', P_bn('Tab Syndopa Plus 125mg'), P_bn('প্রথম ডোজ'), *['☐']*7],
    ['৮:০০ সকাল', P_bn('Tab Pantocid-DSR'), P_bn('সকালবেলার আগে<br/>প্রতিদিন একবার'), *['☐']*7],
    ['১০:০০ সকাল', P_bn('Tab Rosuvas-Gold<br/>Tab Ceftum 500mg<br/>Tab Amlong 5mg<br/>Tab Telma 40mg<br/>Tab Shelcal Neu<br/>Nebulization with Duolin + Budecort'),
     P_bn('সকালবেলার পরে<br/>দ্বিতীয় ডোজ'), *['']*7],
    ['১২:০০ দুপুর', P_bn('Tab Syndopa Plus 125mg'), P_bn('তৃতীয় ডোজ'), *['☐']*7],
    ['৫:০০ বিকাল', P_bn('Tab Syndopa Plus 125mg'), P_bn('চতুর্থ ডোজ'), *['☐']*7],
    ['১০:০০ রাত', P_bn('Tab Ceftum 500mg<br/>Tab Telma 40mg<br/>Nebulization with Duolin + Budecort<br/>Tab Syndopa Plus 125mg'),
     P_bn('রাতের খাবারের পরে<br/>শেষ ডোজ'), *['']*7],
    [P_bn('ঘুমের সময় (HS/SOS)'), P_bn('Syp Looz 20ml'), P_bn('প্রয়োজনে'), *['☐']*7]
]

# Multiline checkboxes for 10:00 AM and 10:00 PM
checkbox_10am = P_bn('<br/>'.join(['☐'] * 6))
checkbox_10pm = P_bn('<br/>'.join(['☐'] * 4))

for col in range(3, 10):
    data[3][col] = checkbox_10am
    data[6][col] = checkbox_10pm

# Create the table
table = Table(data, colWidths=col_widths, repeatRows=1)
table.setStyle(TableStyle([
    ('FONTNAME', (0, 0), (-1, -1), 'NotoSansBengali'),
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
        return self.ph, self.pw

    def draw(self):
        self.canv.saveState()
        table_width, table_height = self.table.wrap(0, 0)
        scale_x = self.pw / table_height
        scale_y = self.ph / table_width
        scale = min(scale_x, scale_y)
        self.canv.translate(0, self.pw)
        self.canv.rotate(-90)
        self.canv.scale(scale, scale)
        self.table.drawOn(self.canv, 0, 0)
        self.canv.restoreState()

# Set up document
dummy_frame = Frame(0, 0, page_width, page_height, leftPadding=0, bottomPadding=0, rightPadding=0, topPadding=0)
doc = BaseDocTemplate(pdf_file, pagesize=A4)
doc.addPageTemplates([PageTemplate(id='rotated_scaled', frames=[dummy_frame])])

# Build PDF
doc.build([RotatedScaledTable(table, page_width, page_height)])
print(f"✅ Bengali+English medication schedule saved as '{pdf_file}'")

