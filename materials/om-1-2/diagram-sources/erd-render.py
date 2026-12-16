from pathlib import Path
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A3, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

for name, filename in (("Arial", "arial.ttf"), ("ArialB", "arialbd.ttf")):
    pdfmetrics.registerFont(TTFont(name, str(Path("C:/Windows/Fonts") / filename)))
pdfmetrics.registerFontFamily("Arial", normal="Arial", bold="ArialB")

W, H = landscape(A3)
INK = "#132538"
MUTED = "#425A70"
TEAL = "#006653"
MINT = "#DFF1E9"
PALE = "#F3F7FA"
LINE = "#BACAD8"
WHITE = "#FFFFFF"
AMBER = "#75491A"
CREAM = "#FCF2E3"
EDGE = "#466781"

c = Canvas("erd.pdf", pagesize=(W, H), pageCompression=1)
c.setTitle("FIN-05 · ОМ2 · ERD оформления и оплаты")
c.setSubject("Логическая модель данных выбранного C2 A")


def rect(x, y, w, h, fill, border=None, radius=0):
    c.setFillColor(HexColor(fill))
    if border:
        c.setStrokeColor(HexColor(border))
        c.setLineWidth(.8)
    c.roundRect(x, H-y-h, w, h, radius, fill=1, stroke=bool(border))


def label(value, x, y, size=10, bold=False, color=INK, center=False):
    c.setFont("ArialB" if bold else "Arial", size)
    c.setFillColor(HexColor(color))
    if center:
        c.drawCentredString(x, H-y, value)
    else:
        c.drawString(x, H-y, value)


def text(value, x, y, w, size=10, leading=13, tone=INK, bold=False):
    opts = ParagraphStyle("body", fontName="ArialB" if bold else "Arial",
                          fontSize=size, leading=leading, textColor=HexColor(tone))
    content = Paragraph(value, opts)
    _, height = content.wrap(w, H)
    content.drawOn(c, x, H-y-height)
    return y+height


def line(points, color=EDGE, width=1.1):
    p = c.beginPath()
    p.moveTo(points[0][0], H-points[0][1])
    for x, y in points[1:]:
        p.lineTo(x, H-y)
    c.setLineWidth(width)
    c.setStrokeColor(HexColor(color))
    c.drawPath(p)


def cardinality(value, x, y):
    width = pdfmetrics.stringWidth(value, "ArialB", 10) + 10
    rect(x-width/2, y-9, width, 17, WHITE, radius=5)
    label(value, x, y+3, size=10, bold=True, color=TEAL, center=True)


def entity(x, y, w, name, title, fields, constraint=None, focus=False):
    fill = MINT if focus else PALE
    height = 43+18*len(fields)+(16 if constraint else 0)
    rect(x, y, w, height, WHITE, TEAL if focus else LINE, radius=6)
    rect(x+1, y+1, w-2, 42, fill, radius=5)
    label(name, x+12, y+17, size=12.2, bold=True)
    label(title, x+12, y+33, size=10, color=MUTED)
    for idx, (field, dtype, key) in enumerate(fields):
        if dtype.endswith(" · NULL"):
            dtype = dtype.removesuffix(" · NULL")
            key = f"{key}, NULL" if key else "NULL"
        baseline = y+55+idx*18
        if idx % 2 == 0:
            rect(x+1, baseline-11, w-2, 16, "#F8FAFC")
        field_font = "ArialB" if "PK" in key else "Arial"
        assert pdfmetrics.stringWidth(field, field_font, 10.5) < 110, field
        assert pdfmetrics.stringWidth(dtype, "Arial", 10) < 100, dtype
        assert pdfmetrics.stringWidth(key, "ArialB", 9.0) < 65, key
        label(field, x+12, baseline, size=10.5, bold="PK" in key)
        label(dtype, x+126, baseline, size=10, color=MUTED)
        label(key, x+231, baseline, size=9, bold=True, color=TEAL)
    if constraint:
        bottom = y+height-6
        label(constraint, x+12, bottom, size=8.7, color=MUTED)
    return y+height


def draw_erd():
    c.bookmarkPage("erd")
    c.addOutlineEntry("ERD хранилища операций", "erd")
    label("FIN-05  /  ОМ2  /  C2 A", 44, 36, size=10.5, color=TEAL, bold=True)
    label("ERD оформления рассрочки", 44, 70, size=28, bold=True)
    label("Хранилище операций · от чекаута до подтверждённой оплаты", 44, 94, size=12, color=MUTED)

    text("<b>PK</b> — первичный ключ · <b>FK</b> — внешний ключ · <b>UQ</b> — уникальность<br/>"
         "<b>EXT</b> — идентификатор внешней системы · <b>NULL</b> — необязательное поле",
         700, 48, 446, size=10.2, leading=14, tone=MUTED)
    line([(44, 108), (W-44, 108)], LINE, .7)

    order_x, app_x, middle_w = 445, 445, 300
    pay_x, event_x, side_w = 54, 836, 300
    order_top, app_top, payment_top, event_top = 125, 305, 250, 250
    val_x, consent_x, terms_x, child_top = 54, 445, 836, 585

    connectors = [
        ([(595, 238), (595, 305)], [("1", 609, 251), ("0..N", 615, 291)]),
        ([(445, 182), (204, 182), (204, 250)], [("1", 428, 170), ("0..1", 225, 236)]),
        ([(745, 182), (986, 182), (986, 250)], [("1", 761, 170), ("0..N", 1007, 236)]),
        ([(445, 350), (354, 350)], [("1", 430, 338), ("0..1", 376, 338)]),
        ([(745, 350), (836, 350)], [("0..1", 766, 338), ("0..N", 815, 338)]),
        ([(500, 526), (500, 557), (204, 557), (204, 585)], [("1", 513, 536), ("0..N", 226, 573)]),
        ([(595, 526), (595, 585)], [("1", 609, 539), ("1", 609, 573)]),
        ([(690, 526), (690, 557), (986, 557), (986, 585)], [("1", 704, 536), ("1..2", 1007, 573)]),
    ]
    for points, marks in connectors:
        line(points)
    for points, marks in connectors:
        for item in marks:
            cardinality(*item)

    assert entity(order_x, order_top, middle_w, "CHECKOUT_ORDER", "Локальная ссылка на заказ партнёра", [
        ("order_id", "UUID", "PK"),
        ("partner_ref", "TEXT", "EXT"),
        ("external_order_ref", "TEXT", "EXT"),
    ], "UQ (partner_ref, external_order_ref)") == 238

    assert entity(app_x, app_top, middle_w, "INSTALLMENT_APPLICATION", "Заявка и состояние операции", [
        ("operation_id", "UUID", "PK"),
        ("order_id", "UUID", "FK"),
        ("bank_ref", "TEXT", "EXT"),
        ("bank_application_ref", "TEXT · NULL", "EXT"),
        ("application_status", "VARCHAR(24)", ""),
        ("order_amount", "NUMERIC(19,4)", ""),
        ("currency_code", "CHAR(3)", ""),
        ("hold_ref", "TEXT", "EXT"),
        ("created_at", "TIMESTAMPTZ", ""),
    ], "UQ (order_id, operation_id) для составных FK", focus=True) == 526

    entity(pay_x, payment_top, side_w, "PAYMENT_CONFIRMATION", "Подтверждённая оплата из действующего контура", [
        ("order_id", "UUID", "PK, FK1, FK2"),
        ("operation_id", "UUID", "FK2, UQ"),
        ("payment_result_ref", "TEXT", "EXT"),
        ("recorded_at", "TIMESTAMPTZ", ""),
    ])
    entity(event_x, event_top, side_w, "PROCESS_EVENT", "Воронка и технический журнал", [
        ("event_id", "UUID", "PK"),
        ("order_id", "UUID", "FK1, FK2"),
        ("operation_id", "UUID · NULL", "FK2"),
        ("event_type", "VARCHAR(32)", ""),
        ("event_code", "VARCHAR(32) · NULL", ""),
        ("occurred_at", "TIMESTAMPTZ", ""),
    ])
    entity(val_x, child_top, side_w, "CHECKOUT_VALIDATION", "Проверка актуальной суммы и брони", [
        ("check_id", "UUID", "PK"),
        ("operation_id", "UUID", "FK"),
        ("checked_amount", "NUMERIC(19,4)", ""),
        ("currency_code", "CHAR(3)", ""),
        ("hold_ref", "TEXT", "EXT"),
        ("hold_active", "BOOLEAN", ""),
        ("checked_at", "TIMESTAMPTZ", ""),
    ])
    entity(consent_x, child_top, middle_w, "CONSENT_RECORD", "Факт отдельного информированного согласия", [
        ("operation_id", "UUID", "PK, FK"),
        ("recorded_at", "TIMESTAMPTZ", ""),
        ("text_version", "TEXT · NULL", ""),
        ("evidence_ref", "TEXT · NULL", ""),
    ])
    entity(terms_x, child_top, side_w, "TERMS_SNAPSHOT", "Подтверждённые и итоговые условия", [
        ("operation_id", "UUID", "PK, FK"),
        ("terms_kind", "VARCHAR(24)", "PK"),
        ("term_value", "SMALLINT", ""),
        ("term_unit", "VARCHAR(12)", ""),
        ("rate_pct", "NUMERIC(9,4) · NULL", ""),
        ("monthly_payment", "NUMERIC(19,4)", ""),
        ("currency_code", "CHAR(3)", ""),
        ("recorded_at", "TIMESTAMPTZ", ""),
    ])

    text("<b>Кратности.</b> Число у сущности показывает, сколько её записей может быть связано с одной записью на другом конце. "
         "<b>N</b> означает «многие».", 54, 792, W-108, 9.5, 12, tone=MUTED)
    line([(44, 814), (W-44, 814)], LINE, .65)
    c.showPage()


# Palette used for the single-page ERD in the Overleaf project.
INK = "#151515"
MUTED = "#3C3C3C"
TEAL = "#1A1A1A"
MINT = "#EFEFEF"
PALE = "#F2F2F2"
LINE = "#A9A9A9"
EDGE = "#404040"

if __name__ == "__main__":
    draw_erd()
    c.save()
