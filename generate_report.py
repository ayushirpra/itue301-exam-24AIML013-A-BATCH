"""
SwiftParcel – ITUE301 Practical Exam Report Generator
Generates 24AIML013_SetA_Report.docx
"""

from docx import Document
from docx.shared import Pt, Inches, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

doc = Document()

# ─────────────────────────────────────────────
# PAGE SETUP
# ─────────────────────────────────────────────
section = doc.sections[0]
section.page_width  = Inches(8.27)   # A4
section.page_height = Inches(11.69)
section.left_margin   = Inches(1.25)
section.right_margin  = Inches(1.0)
section.top_margin    = Inches(1.0)
section.bottom_margin = Inches(1.0)

# ─────────────────────────────────────────────
# STYLES HELPERS
# ─────────────────────────────────────────────
DARK_BLUE  = RGBColor(0x1A, 0x1A, 0x2E)
ACCENT_RED = RGBColor(0xE9, 0x45, 0x60)
LIGHT_GRAY = RGBColor(0xF3, 0xF4, 0xF6)
MID_GRAY   = RGBColor(0x6B, 0x72, 0x80)
WHITE      = RGBColor(0xFF, 0xFF, 0xFF)
CODE_BG    = RGBColor(0xF8, 0xF9, 0xFA)

BODY_FONT = "Calibri"
HEADING_FONT = "Calibri"
CODE_FONT = "Courier New"


def set_cell_bg(cell, hex_color: str):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_color)
    tcPr.append(shd)


def set_cell_border(cell, **kwargs):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement('w:tcBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        if edge in kwargs:
            el = OxmlElement(f'w:{edge}')
            for k, v in kwargs[edge].items():
                el.set(qn(f'w:{k}'), v)
            tcBorders.append(el)
    tcPr.append(tcBorders)


def add_heading(text, level=1, color=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(text)
    run.font.name = HEADING_FONT
    if level == 1:
        run.font.size = Pt(16)
        run.font.bold = True
        run.font.color.rgb = DARK_BLUE
        p.paragraph_format.space_before = Pt(18)
        p.paragraph_format.space_after  = Pt(6)
    elif level == 2:
        run.font.size = Pt(13)
        run.font.bold = True
        run.font.color.rgb = ACCENT_RED if color is None else color
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after  = Pt(4)
    elif level == 3:
        run.font.size = Pt(11)
        run.font.bold = True
        run.font.color.rgb = DARK_BLUE
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after  = Pt(2)
    # Underline rule for h1
    if level == 1:
        pPr = p._p.get_or_add_pPr()
        pBdr = OxmlElement('w:pBdr')
        bottom = OxmlElement('w:bottom')
        bottom.set(qn('w:val'), 'single')
        bottom.set(qn('w:sz'), '6')
        bottom.set(qn('w:space'), '4')
        bottom.set(qn('w:color'), 'E94560')
        pBdr.append(bottom)
        pPr.append(pBdr)
    return p


def add_body(text, bold=False, italic=False, indent=False):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = BODY_FONT
    run.font.size = Pt(10.5)
    run.font.bold = bold
    run.font.italic = italic
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.space_before = Pt(0)
    if indent:
        p.paragraph_format.left_indent = Inches(0.3)
    return p


def add_bullet(text, level=0):
    p = doc.add_paragraph(style='List Bullet')
    run = p.add_run(text)
    run.font.name = BODY_FONT
    run.font.size = Pt(10.5)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.left_indent = Inches(0.3 + 0.2 * level)
    return p


def add_code(text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = CODE_FONT
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(0x1F, 0x25, 0x2D)
    p.paragraph_format.left_indent  = Inches(0.3)
    p.paragraph_format.right_indent = Inches(0.3)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after  = Pt(2)
    # light background shading on the paragraph
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), 'F1F3F5')
    pPr.append(shd)
    return p


def add_placeholder(label: str):
    """Insert a clearly labelled placeholder box for a missing screenshot."""
    p = doc.add_paragraph()
    run = p.add_run(f"[ SCREENSHOT PLACEHOLDER – {label} ]")
    run.font.name  = BODY_FONT
    run.font.size  = Pt(10)
    run.font.bold  = True
    run.font.color.rgb = RGBColor(0xB4, 0x50, 0x09)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after  = Pt(2)
    # orange border
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), 'FFF3CD')
    pPr.append(shd)


def add_caption(text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name   = BODY_FONT
    run.font.size   = Pt(9)
    run.font.italic = True
    run.font.color.rgb = MID_GRAY
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(10)


def make_table(headers, rows, col_widths=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    # Header row
    hdr_row = table.rows[0]
    for i, h in enumerate(headers):
        cell = hdr_row.cells[i]
        set_cell_bg(cell, '1A1A2E')
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        run.font.name  = BODY_FONT
        run.font.size  = Pt(9.5)
        run.font.bold  = True
        run.font.color.rgb = WHITE
    # Data rows
    for r_idx, row_data in enumerate(rows):
        row = table.rows[r_idx + 1]
        bg = 'FFFFFF' if r_idx % 2 == 0 else 'F8F9FA'
        for c_idx, val in enumerate(row_data):
            cell = row.cells[c_idx]
            set_cell_bg(cell, bg)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            run = p.add_run(str(val))
            run.font.name = BODY_FONT
            run.font.size = Pt(9.5)
    # Column widths
    if col_widths:
        for i, w in enumerate(col_widths):
            for row in table.rows:
                row.cells[i].width = Inches(w)
    doc.add_paragraph()  # spacing after table
    return table


def add_page_break():
    doc.add_page_break()


def hr():
    p = doc.add_paragraph()
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '4')
    bottom.set(qn('w:space'), '1')
    bottom.set(qn('w:color'), 'E5E7EB')
    pBdr.append(bottom)
    pPr.append(pBdr)


# ─────────────────────────────────────────────
# ADD PAGE NUMBERS (footer)
# ─────────────────────────────────────────────
def add_page_numbers():
    section = doc.sections[0]
    footer = section.footer
    footer_para = footer.paragraphs[0]
    footer_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer_para.clear()
    run = footer_para.add_run("SwiftParcel | ITUE301 Practical Exam | 24AIML013   –   Page ")
    run.font.name = BODY_FONT
    run.font.size = Pt(9)
    run.font.color.rgb = MID_GRAY
    # Page number field
    fldChar1 = OxmlElement('w:fldChar')
    fldChar1.set(qn('w:fldCharType'), 'begin')
    instrText = OxmlElement('w:instrText')
    instrText.text = 'PAGE'
    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'end')
    run2 = footer_para.add_run()
    run2.font.name = BODY_FONT
    run2.font.size = Pt(9)
    run2.font.color.rgb = MID_GRAY
    run2._r.append(fldChar1)
    run2._r.append(instrText)
    run2._r.append(fldChar2)


add_page_numbers()

# ══════════════════════════════════════════════════════
# SECTION 0 — COVER PAGE
# ══════════════════════════════════════════════════════
def cover_page():
    # Top colour banner via paragraph shading
    p = doc.add_paragraph()
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), '1A1A2E')
    pPr.append(shd)
    run = p.add_run(" " * 120)
    run.font.size = Pt(28)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(0)

    for _ in range(4):
        p2 = doc.add_paragraph()
        pPr2 = p2._p.get_or_add_pPr()
        shd2 = OxmlElement('w:shd')
        shd2.set(qn('w:val'), 'clear')
        shd2.set(qn('w:color'), 'auto')
        shd2.set(qn('w:fill'), '1A1A2E')
        pPr2.append(shd2)

    doc.add_paragraph()
    doc.add_paragraph()

    # University name
    p_univ = doc.add_paragraph()
    p_univ.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p_univ.add_run("CHARUSAT University – CSPIT")
    r.font.name = HEADING_FONT
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = MID_GRAY

    doc.add_paragraph()

    # Course code
    p_course = doc.add_paragraph()
    p_course.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r2 = p_course.add_run("ITUE301 – Advanced Web Development Frameworks")
    r2.font.name = HEADING_FONT
    r2.font.size = Pt(12)
    r2.font.bold = True
    r2.font.color.rgb = ACCENT_RED

    doc.add_paragraph()
    doc.add_paragraph()

    # Main title
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r3 = p_title.add_run("SwiftParcel")
    r3.font.name = HEADING_FONT
    r3.font.size = Pt(36)
    r3.font.bold = True
    r3.font.color.rgb = DARK_BLUE

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r4 = p_sub.add_run("Courier Booking & Tracking System")
    r4.font.name = HEADING_FONT
    r4.font.size = Pt(18)
    r4.font.bold = False
    r4.font.color.rgb = MID_GRAY

    doc.add_paragraph()

    # Accent line
    p_line = doc.add_paragraph()
    p_line.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pPr3 = p_line._p.get_or_add_pPr()
    shd3 = OxmlElement('w:shd')
    shd3.set(qn('w:val'), 'clear')
    shd3.set(qn('w:color'), 'auto')
    shd3.set(qn('w:fill'), 'E94560')
    pPr3.append(shd3)
    r5 = p_line.add_run(" " * 60)
    r5.font.size = Pt(4)

    doc.add_paragraph()
    doc.add_paragraph()

    # Student details table
    details = [
        ("Student Name",  "Ayushi Hirpara"),
        ("Roll Number",   "24AIML013"),
        ("Branch",        "Artificial Intelligence and Machine Learning"),
        ("Set",           "Set A"),
        ("Institute",     "CSPIT, CHARUSAT University"),
        ("Submission Date", "08 December 2026"),
    ]
    table = doc.add_table(rows=len(details), cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, (k, v) in enumerate(details):
        row = table.rows[i]
        row.cells[0].width = Inches(2.2)
        row.cells[1].width = Inches(3.8)
        set_cell_bg(row.cells[0], 'F3F4F6')
        set_cell_bg(row.cells[1], 'FFFFFF')
        pk = row.cells[0].paragraphs[0]
        pk.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        rk = pk.add_run(k)
        rk.font.name = BODY_FONT
        rk.font.size = Pt(10.5)
        rk.font.bold = True
        rk.font.color.rgb = DARK_BLUE
        pv = row.cells[1].paragraphs[0]
        rv = pv.add_run(v)
        rv.font.name = BODY_FONT
        rv.font.size = Pt(10.5)
        rv.font.color.rgb = RGBColor(0x37, 0x41, 0x51)

    doc.add_paragraph()
    add_page_break()

cover_page()

# ══════════════════════════════════════════════════════
# SECTION 1 — TABLE OF CONTENTS (manual)
# ══════════════════════════════════════════════════════
add_heading("Table of Contents", level=1)

toc_entries = [
    ("1",  "Introduction and Problem Statement", "3"),
    ("2",  "Objectives", "3"),
    ("3",  "Technologies Used", "4"),
    ("4",  "System Architecture and Folder Structure", "4"),
    ("5",  "Database Design", "5"),
    ("6",  "Frontend Implementation", "6"),
    ("7",  "Backend Implementation", "8"),
    ("8",  "MongoDB and Mongoose", "10"),
    ("9",  "Caching – node-cache", "11"),
    ("10", "Event-Driven Processing – EventEmitter", "12"),
    ("11", "Lazy Loading – AgentPanel", "13"),
    ("12", "Testing and Results", "14"),
    ("13", "Richardson Maturity Model", "16"),
    ("14", "Scaling Analysis", "16"),
    ("15", "Conclusion", "17"),
]

toc_table = doc.add_table(rows=len(toc_entries), cols=3)
toc_table.alignment = WD_TABLE_ALIGNMENT.LEFT
for i, (num, title, pg) in enumerate(toc_entries):
    row = toc_table.rows[i]
    bg = 'FFFFFF' if i % 2 == 0 else 'F8F9FA'
    for c in row.cells:
        set_cell_bg(c, bg)
    row.cells[0].width = Inches(0.4)
    row.cells[1].width = Inches(5.3)
    row.cells[2].width = Inches(0.6)
    for ci, val in enumerate([num, title, pg]):
        p = row.cells[ci].paragraphs[0]
        r = p.add_run(val)
        r.font.name = BODY_FONT
        r.font.size = Pt(10.5)
        if ci == 0:
            r.font.bold = True
            r.font.color.rgb = ACCENT_RED
        elif ci == 2:
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            r.font.color.rgb = MID_GRAY
        else:
            r.font.color.rgb = DARK_BLUE

doc.add_paragraph()
add_page_break()

# ══════════════════════════════════════════════════════
# SECTION 1 — INTRODUCTION
# ══════════════════════════════════════════════════════
add_heading("1. Introduction and Problem Statement", level=1)
add_body(
    "Traditional courier booking systems rely heavily on manual processes: customers telephone operators, "
    "agents update status via spreadsheets, and tracking involves phone calls or SMS received asynchronously. "
    "This creates delays, lack of real-time visibility, and difficulty in scaling to multiple hubs."
)
add_body(
    "SwiftParcel is a full-stack web application that digitises the end-to-end courier workflow. "
    "Customers register, log in, book parcels from operational hubs, and monitor parcel status. "
    "Agents manage hub availability and advance parcel statuses through a defined lifecycle. "
    "The system is designed to demonstrate advanced web development concepts including JWT-based "
    "authentication, role-based access control, server-side caching, asynchronous event-driven "
    "notifications, and React code-splitting via lazy loading."
)

# ══════════════════════════════════════════════════════
# SECTION 2 — OBJECTIVES
# ══════════════════════════════════════════════════════
add_heading("2. Objectives", level=1)

objectives = [
    "Build a three-collection MongoDB database (Customer, Hub, Parcel) with Mongoose schemas, validations, and compound indexing.",
    "Implement JWT authentication (1-hour expiry) with bcrypt password hashing; passwords must never appear in API responses.",
    "Provide eight REST API endpoints following consistent URL conventions and HTTP status codes.",
    "Calculate parcel charges on the backend only using the formula: Base = ₹50 + ₹20 × kg; Express × 1.5.",
    "Cache the GET /hubs response using node-cache with a 60-second TTL and expose X-Cache headers.",
    "Implement asynchronous SMS notification via Node.js EventEmitter; API must return before the notification completes.",
    "Build a React frontend with AuthContext, ProtectedRoute, and four pages: Login, BookParcel, MyParcels, AgentPanel.",
    "Lazy-load AgentPanel using React.lazy() and Suspense to produce a separate Vite chunk.",
    "Demonstrate all features with working test cases and documented evidence.",
]
for obj in objectives:
    add_bullet(obj)

# ══════════════════════════════════════════════════════
# SECTION 3 — TECHNOLOGIES
# ══════════════════════════════════════════════════════
add_heading("3. Technologies Used", level=1)

make_table(
    ["Layer", "Technology", "Version", "Purpose"],
    [
        ["Frontend",    "React",           "18.2",  "Component-based UI"],
        ["Frontend",    "Vite",            "5.4",   "Build tool and dev server"],
        ["Frontend",    "React Router",    "6.22",  "Client-side routing"],
        ["Backend",     "Node.js",         "24.x",  "JavaScript runtime"],
        ["Backend",     "Express.js",      "4.18",  "HTTP server and routing"],
        ["Database",    "MongoDB",         "7.x",   "Document store"],
        ["Database",    "Mongoose",        "8.4",   "ODM – schema & validation"],
        ["Auth",        "jsonwebtoken",    "9.0",   "JWT generation/verification"],
        ["Auth",        "bcryptjs",        "2.4",   "Password hashing"],
        ["Caching",     "node-cache",      "5.1",   "In-memory key-value cache"],
        ["Events",      "EventEmitter",    "built-in", "Async notification bus"],
    ],
    col_widths=[1.1, 1.3, 0.8, 2.6]
)

# ══════════════════════════════════════════════════════
# SECTION 4 — ARCHITECTURE
# ══════════════════════════════════════════════════════
add_heading("4. System Architecture and Folder Structure", level=1)

add_heading("4.1 Architecture Overview", level=2)
add_body(
    "SwiftParcel follows a classic three-tier architecture. The React frontend communicates with the "
    "Express backend exclusively through the versioned REST API (/api/v1/...). The backend applies "
    "middleware layers (request logger → auth guard → role check → route handler → error handler) "
    "before touching MongoDB. node-cache sits in memory within the backend process. The EventEmitter "
    "notification fires asynchronously after a parcel save without blocking the HTTP response."
)

add_heading("4.2 Folder Structure", level=2)
structure = [
    "24AIML013/",
    "├── backend/",
    "│   ├── cache/hubCache.js         ← node-cache instance and key",
    "│   ├── events/notifier.js        ← ParcelNotifier EventEmitter",
    "│   ├── middleware/",
    "│   │   ├── authGuard.js          ← JWT verification",
    "│   │   ├── authorize.js          ← Role-based access control",
    "│   │   ├── errorHandler.js       ← Global error handler",
    "│   │   ├── requestLogger.js      ← Method/path/status/time logging",
    "│   │   └── validateParcel.js     ← Input validation before DB",
    "│   ├── models/",
    "│   │   ├── Customer.js           ← User schema",
    "│   │   ├── Hub.js                ← Hub schema",
    "│   │   └── Parcel.js             ← Parcel schema + STATUS_SEQUENCE",
    "│   ├── routes/",
    "│   │   ├── auth.js               ← Register / Login",
    "│   │   ├── hubs.js               ← GET + PATCH hubs",
    "│   │   └── parcels.js            ← Book / My / Cancel / Status",
    "│   ├── seed.js                   ← Seed 4 hubs",
    "│   └── server.js                 ← Express entry point (port 5001)",
    "├── frontend/",
    "│   ├── src/",
    "│   │   ├── context/AuthContext.jsx",
    "│   │   ├── components/",
    "│   │   │   ├── NavBar.jsx",
    "│   │   │   ├── ParcelCard.jsx",
    "│   │   │   └── ProtectedRoute.jsx",
    "│   │   ├── pages/",
    "│   │   │   ├── Login.jsx",
    "│   │   │   ├── BookParcel.jsx",
    "│   │   │   ├── MyParcels.jsx",
    "│   │   │   └── AgentPanel.jsx    ← lazy-loaded chunk",
    "│   │   └── App.jsx               ← Routes + React.lazy()",
    "│   └── vite.config.js",
    "├── .env.example",
    "├── .gitignore",
    "└── README.md",
]
for line in structure:
    add_code(line)

add_page_break()

# ══════════════════════════════════════════════════════
# SECTION 5 — DATABASE DESIGN
# ══════════════════════════════════════════════════════
add_heading("5. Database Design", level=1)
add_body(
    "MongoDB is used as the primary database with three collections. Mongoose provides schema definition, "
    "field-level validation, virtuals, and hooks. All collections include Mongoose timestamps (createdAt, updatedAt)."
)

add_heading("5.1 Customer Collection", level=2)
make_table(
    ["Field", "Type", "Constraints", "Notes"],
    [
        ["name",      "String",   "required, trim",                "Full name"],
        ["email",     "String",   "required, unique, lowercase",   "Login identifier"],
        ["password",  "String",   "required, select: false",       "bcrypt hash – never returned"],
        ["phone",     "String",   "optional",                      "Contact number"],
        ["role",      "String",   "enum: customer/agent/admin",    "Default: customer"],
        ["createdAt", "Date",     "auto (timestamps)",             ""],
        ["updatedAt", "Date",     "auto (timestamps)",             ""],
    ],
    col_widths=[1.1, 0.9, 2.1, 2.1]
)

add_heading("5.2 Hub Collection", level=2)
make_table(
    ["Field", "Type", "Constraints", "Notes"],
    [
        ["name",          "String",  "required, trim",             "Hub display name"],
        ["city",          "String",  "required, trim",             "City location"],
        ["pincode",       "String",  "regex /^\\d{6}$/",          "6-digit postal code"],
        ["isOperational", "Boolean", "default: true",              "Controls booking eligibility"],
        ["createdAt",     "Date",    "auto",                       ""],
        ["updatedAt",     "Date",    "auto",                       ""],
    ],
    col_widths=[1.3, 0.9, 1.9, 2.1]
)

add_heading("5.3 Parcel Collection", level=2)
make_table(
    ["Field", "Type", "Constraints", "Notes"],
    [
        ["trackingId",      "String",    "unique, auto-generated pre-save", "Format: SWP{timestamp}{rand}"],
        ["customerId",      "ObjectId",  "ref: Customer, required",         "Foreign key"],
        ["originHubId",     "ObjectId",  "ref: Hub, required",              "Foreign key"],
        ["destinationCity", "String",    "required, trim",                  ""],
        ["weightKg",        "Number",    "min: 0.1, max: 30, required",     ""],
        ["serviceType",     "String",    "enum: standard/express",          "Default: standard"],
        ["charge",          "Number",    "min: 0",                          "Backend-calculated"],
        ["status",          "String",    "enum (6 values)",                 "Default: booked"],
        ["createdAt",       "Date",      "auto",                            ""],
        ["updatedAt",       "Date",      "auto",                            ""],
    ],
    col_widths=[1.4, 0.9, 2.0, 1.9]
)

add_heading("5.4 Status Lifecycle", level=2)
add_body("Parcel status follows a strict one-direction sequence:")
p = doc.add_paragraph()
run = p.add_run("booked  →  picked_up  →  in_transit  →  out_for_delivery  →  delivered")
run.font.name = CODE_FONT
run.font.size = Pt(10)
run.font.bold = True
run.font.color.rgb = DARK_BLUE
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(4)
p.paragraph_format.space_after  = Pt(4)
add_body("A customer may also transition directly from booked → cancelled. No backward transitions are possible.")

add_heading("5.5 Compound Index", level=2)
add_code("parcelSchema.index({ customerId: 1, createdAt: -1 });")
add_body(
    "This index optimises GET /parcels/my which queries by customerId and sorts by createdAt descending. "
    "Without the index, every query would perform a full collection scan."
)

add_page_break()

# ══════════════════════════════════════════════════════
# SECTION 6 — FRONTEND
# ══════════════════════════════════════════════════════
add_heading("6. Frontend Implementation", level=1)
add_body(
    "The frontend is a single-page application built with React 18 and Vite 5. React Router v6 manages "
    "client-side navigation. Authentication state is shared globally via a custom AuthContext. "
    "All API calls are proxied through Vite's dev-server proxy (/api → localhost:5001) to avoid CORS issues during development."
)

add_heading("6.1 Pages", level=2)
make_table(
    ["Page", "Route", "Role", "Key Features"],
    [
        ["Login",      "/login",      "Public",    "Register + Login form; role-based redirect on success"],
        ["BookParcel", "/book",       "Customer",  "Hub dropdown, destination, weight, service type; live charge preview; shows tracking ID on success"],
        ["MyParcels",  "/my-parcels", "Customer",  "Fetches parcels with JWT; loading/error states; status filter pills; cancel button; UI update without refetch"],
        ["AgentPanel", "/agent",      "Agent/Admin","Hub toggle; parcel status advance; lazy loaded via React.lazy()"],
    ],
    col_widths=[1.1, 1.2, 1.1, 2.8]
)

add_heading("6.2 Components", level=2)
make_table(
    ["Component", "Props / Responsibilities"],
    [
        ["NavBar",         "Links change based on user role; Logout clears AuthContext and localStorage"],
        ["ProtectedRoute", "Redirects to /login if no user; renders 'Access denied' for wrong role"],
        ["ParcelCard",     "trackingId, destinationCity, weightKg, serviceType, status, charge, onCancel; coloured status pill; EXPRESS badge; Cancel only when status=booked"],
        ["AuthContext",    "Provides user, token, login(), logout(); persists to localStorage; consumed via useAuth() hook"],
    ],
    col_widths=[1.5, 4.7]
)

add_heading("6.3 Live Charge Calculation (BookParcel)", level=2)
add_body(
    "The BookParcel page mirrors the backend formula in JavaScript to show the user a real-time estimate. "
    "The frontend value is for display only — the backend independently recalculates and stores the authoritative charge."
)
add_code("function calcCharge(weight, serviceType) {")
add_code("  const base = 50 + 20 * weight;")
add_code("  return Math.round(serviceType === 'express' ? base * 1.5 : base);")
add_code("}")

add_heading("6.4 MyParcels – 401 Handling and UI Update", level=2)
add_body(
    "If the backend returns 401 (expired/invalid token), the page immediately calls logout() and "
    "redirects the user to /login — preventing stale sessions from accessing data. "
    "After a successful cancel PATCH, the parcel's status is updated in local React state without "
    "triggering a refetch, keeping the UI responsive."
)

add_heading("6.5 Routing and Navigation", level=2)
add_code("// App.jsx")
add_code("const AgentPanel = lazy(() => import('./pages/AgentPanel.jsx'));")
add_code("")
add_code("<Route path='/agent' element={")
add_code("  <ProtectedRoute roles={['agent', 'admin']}>")
add_code("    <Suspense fallback={<div>Loading Agent Panel...</div>}>")
add_code("      <AgentPanel />")
add_code("    </Suspense>")
add_code("  </ProtectedRoute>")
add_code("} />")

add_heading("6.6 Screenshot – MyParcels Page", level=2)
add_placeholder("MyParcels page – open http://localhost:5173/my-parcels as a customer with booked parcels. "
                "Capture ParcelCards with status badges (coloured pills), the EXPRESS tag on express parcels, "
                "and the status filter row at the top.")
add_caption("Figure 1 – MyParcels page showing ParcelCards, status badges, EXPRESS tag, and filter row.")

add_page_break()

# ══════════════════════════════════════════════════════
# SECTION 7 — BACKEND
# ══════════════════════════════════════════════════════
add_heading("7. Backend Implementation", level=1)
add_body(
    "The Express server runs on port 5001. All routes are prefixed /api/v1/. Five middleware layers "
    "are applied globally: CORS, JSON body parsing, requestLogger, routes, 404 handler, and global error handler."
)

add_heading("7.1 API Endpoint Reference", level=2)
make_table(
    ["Method", "Endpoint", "Auth", "Role", "Description"],
    [
        ["POST",  "/api/v1/auth/register",        "None",   "–",           "Register a new customer; always assigns role=customer"],
        ["POST",  "/api/v1/auth/login",            "None",   "–",           "Login; returns JWT (1h) and user object"],
        ["GET",   "/api/v1/hubs",                  "None",   "–",           "List all hubs; cached 60s; X-Cache header"],
        ["PATCH", "/api/v1/hubs/:id",              "Bearer", "agent/admin", "Toggle isOperational; invalidates cache"],
        ["POST",  "/api/v1/parcels",               "Bearer", "customer",    "Book parcel; validates hub; calculates charge; fires notification"],
        ["GET",   "/api/v1/parcels/my",            "Bearer", "customer",    "Own parcels sorted by createdAt desc; hub name/city populated"],
        ["PATCH", "/api/v1/parcels/:id/cancel",    "Bearer", "customer",    "Cancel if status=booked and parcel belongs to user"],
        ["PATCH", "/api/v1/parcels/:id/status",    "Bearer", "agent/admin", "Advance status one step forward in STATUS_SEQUENCE"],
    ],
    col_widths=[0.65, 2.2, 0.75, 1.0, 2.6]
)

add_heading("7.2 Middleware Pipeline", level=2)
make_table(
    ["Middleware", "File", "Responsibility"],
    [
        ["requestLogger",  "middleware/requestLogger.js", "Logs method, path, status code, response time using res.on('finish')"],
        ["authGuard",      "middleware/authGuard.js",     "Verifies Bearer token; attaches decoded {id, role} to req.user"],
        ["authorize",      "middleware/authorize.js",     "Checks req.user.role against allowed roles; returns 403 if denied"],
        ["validateParcel", "middleware/validateParcel.js","Validates originHubId, destinationCity, weightKg range, serviceType enum before DB"],
        ["errorHandler",   "middleware/errorHandler.js",  "Catches ValidationError (400), duplicate key (409), CastError (400), and 500"],
        ["404 handler",    "server.js",                  "Returns {success:false, message:'Route not found'} for unknown routes"],
    ],
    col_widths=[1.4, 2.0, 2.8]
)

add_heading("7.3 Charge Calculation Formula", level=2)
add_body("The charge is computed entirely on the backend in parcels.js:")
add_code("function calcCharge(weightKg, serviceType) {")
add_code("  const base = 50 + 20 * weightKg;")
add_code("  const charge = serviceType === 'express' ? base * 1.5 : base;")
add_code("  return Math.round(charge);")
add_code("}")
add_body("Examples: 5 kg standard = ₹150, 5 kg express = ₹225 (150 × 1.5), 2 kg standard = ₹90.")

add_heading("7.4 Authentication Flow", level=2)
add_body(
    "Registration hashes the password with bcrypt (salt rounds: 10) and stores only the hash. "
    "The password field has select: false in the Mongoose schema, so it is excluded from all "
    "normal queries unless explicitly requested with .select('+password'). "
    "JWT is signed with the secret from process.env.JWT_SECRET with a 1-hour expiry. "
    "The payload contains only {id, role} — no sensitive data."
)

add_heading("7.5 Screenshot – POST /api/v1/parcels (201 Created)", level=2)
add_placeholder("Open Postman. POST http://localhost:5001/api/v1/parcels with Bearer token (customer). "
                "Body: {originHubId, destinationCity, weightKg, serviceType}. "
                "Capture the full response showing HTTP 201, trackingId, charge, and status=booked.")
add_caption("Figure 2 – Postman: POST /api/v1/parcels returning HTTP 201 with tracking ID and charge.")

add_heading("7.6 Screenshot – Error Response (400 / 409)", level=2)
add_placeholder("In Postman, POST /api/v1/auth/register with an already-registered email to get 409, "
                "OR POST /api/v1/parcels with weightKg=99 to get 400. "
                "Capture the full error response body and HTTP status code.")
add_caption("Figure 3 – Postman: Error response showing HTTP 400 or 409 with structured error message.")

add_page_break()

# ══════════════════════════════════════════════════════
# SECTION 8 — MONGOOSE
# ══════════════════════════════════════════════════════
add_heading("8. MongoDB and Mongoose", level=1)

add_heading("8.1 Schema Validation", level=2)
add_body(
    "Each Mongoose schema enforces data integrity at the ODM layer before any database write. "
    "Key validations include:"
)
bullets = [
    "Customer.email: unique index enforced at MongoDB level; Mongoose checks for duplicates and throws code 11000.",
    "Hub.pincode: custom validator using /^\\d{6}$/ — rejects non-numeric or wrong-length values.",
    "Parcel.weightKg: Mongoose min/max validators (0.1 – 30); also checked in validateParcel middleware.",
    "Parcel.serviceType: enum whitelist ['standard', 'express'].",
    "Parcel.status: enum includes all five lifecycle values plus 'cancelled'.",
]
for b in bullets:
    add_bullet(b)

add_heading("8.2 Pre-save Hook – Tracking ID Generation", level=2)
add_code("parcelSchema.pre('save', function (next) {")
add_code("  if (!this.trackingId) {")
add_code("    this.trackingId = 'SWP' + Date.now() + Math.floor(Math.random() * 1000);")
add_code("  }")
add_code("  next();")
add_code("});")
add_body(
    "The tracking ID is generated automatically on first save using the current Unix timestamp "
    "plus a random 3-digit suffix, producing IDs like SWP1796718215186893. "
    "The unique index on trackingId guarantees no collisions are persisted."
)

add_heading("8.3 Population", level=2)
add_body("GET /parcels/my uses Mongoose populate to replace the originHubId ObjectId with the hub's name and city:")
add_code("Parcel.find({ customerId: req.user.id })")
add_code("  .populate('originHubId', 'name city')")
add_code("  .sort({ createdAt: -1 });")

add_heading("8.4 Screenshot – MongoDB Compass", level=2)
add_placeholder("Open MongoDB Compass. Connect to mongodb://localhost:27017/swiftparcel. "
                "Open the parcels collection. Click on any document to expand it. "
                "Capture the document showing all fields: trackingId, customerId, originHubId, "
                "destinationCity, weightKg, serviceType, charge, status, createdAt, updatedAt.")
add_caption("Figure 4 – MongoDB Compass showing a saved Parcel document with all fields.")

add_page_break()

# ══════════════════════════════════════════════════════
# SECTION 9 — CACHING
# ══════════════════════════════════════════════════════
add_heading("9. Caching – node-cache", level=1)

add_heading("9.1 Implementation", level=2)
add_body(
    "node-cache is an in-process, in-memory key-value store. It is configured with a 60-second TTL "
    "and a 120-second cleanup period. The cache is instantiated once as a module singleton "
    "(cache/hubCache.js) so all requests share the same instance."
)
add_code("const cache = new NodeCache({ stdTTL: 60, checkperiod: 120 });")
add_code("const HUB_CACHE_KEY = 'hubs:all';")

add_heading("9.2 Cache Flow", level=2)
steps = [
    "GET /api/v1/hubs checks cache.get('hubs:all').",
    "If a cached value exists: sets X-Cache: HIT header and returns the cached array immediately.",
    "If no cached value: queries MongoDB, stores the result with cache.set(), sets X-Cache: MISS.",
    "PATCH /api/v1/hubs/:id (agent) toggles the hub and calls cache.del('hubs:all') to invalidate.",
    "The next GET after invalidation will be a MISS and will re-query MongoDB.",
]
for i, s in enumerate(steps, 1):
    add_bullet(f"Step {i}: {s}")

add_heading("9.3 Code – GET /hubs Route", level=2)
add_code("const cached = cache.get(HUB_CACHE_KEY);")
add_code("if (cached) {")
add_code("  res.set('X-Cache', 'HIT');")
add_code("  return res.json({ success: true, data: cached });")
add_code("}")
add_code("const hubs = await Hub.find();")
add_code("cache.set(HUB_CACHE_KEY, hubs);")
add_code("res.set('X-Cache', 'MISS');")
add_code("res.json({ success: true, data: hubs });")

add_heading("9.4 Measured Response Times", level=2)
add_body("All measurements are from actual server log output using the requestLogger middleware:")
make_table(
    ["Request #", "Operation", "X-Cache", "Response Time", "Notes"],
    [
        ["1", "GET /api/v1/hubs",          "MISS", "~10 ms", "Cold start, DB query"],
        ["2", "GET /api/v1/hubs",          "HIT",  "~1 ms",  "Served from memory"],
        ["3", "GET /api/v1/hubs",          "HIT",  "~1 ms",  "Served from memory"],
        ["4", "PATCH /hubs/:id (toggle)",  "–",    "–",      "Cache invalidated"],
        ["5", "GET /api/v1/hubs",          "MISS", "~2 ms",  "Re-queried MongoDB"],
        ["6", "GET /api/v1/hubs",          "HIT",  "~1 ms",  "Served from memory"],
    ],
    col_widths=[0.75, 2.2, 0.85, 1.3, 1.6]
)
add_body("Average MISS response time: ~6 ms. Average HIT response time: ~1 ms.")

add_heading("9.5 Screenshot – X-Cache Headers in Postman", level=2)
add_placeholder("In Postman, send GET http://localhost:5001/api/v1/hubs. "
                "In the response panel click Headers tab. "
                "Capture showing X-Cache: MISS on first request. "
                "Send again and capture X-Cache: HIT. Place both captures side by side or stacked.")
add_caption("Figure 5 – Postman response headers showing X-Cache: MISS (top) and X-Cache: HIT (bottom).")

add_page_break()

# ══════════════════════════════════════════════════════
# SECTION 10 — EVENTEMITTER
# ══════════════════════════════════════════════════════
add_heading("10. Event-Driven Processing – EventEmitter", level=1)

add_heading("10.1 Design", level=2)
add_body(
    "A custom ParcelNotifier class extends Node.js EventEmitter. A single shared instance is "
    "exported from events/notifier.js and imported wherever an event needs to be emitted. "
    "This decouples the booking route from the notification logic."
)
add_code("class ParcelNotifier extends EventEmitter {}")
add_code("const notifier = new ParcelNotifier();")
add_code("module.exports = notifier;")

add_heading("10.2 Event Emission (parcels.js)", level=2)
add_body(
    "After the parcel is successfully saved to MongoDB, the event is emitted without await. "
    "The HTTP response is sent immediately after, before any notification work begins."
)
add_code("notifier.emit('parcel-booked', {")
add_code("  trackingId: parcel.trackingId,")
add_code("  destinationCity: parcel.destinationCity,")
add_code("  email: customer.email")
add_code("});")
add_code("res.status(201).json({ success: true, data: parcel }); // responds NOW")

add_heading("10.3 Listener (notifier.js)", level=2)
add_code("notifier.on('parcel-booked', (data) => {")
add_code("  console.log(`[NOTIFY] start ${new Date().toISOString()}`);")
add_code("  setTimeout(() => {")
add_code("    console.log(`[NOTIFY] done  ${new Date().toISOString()}`);")
add_code("  }, 2000);  // simulate 2-second SMS dispatch")
add_code("});")

add_heading("10.4 Proof of Asynchronous Behaviour", level=2)
add_body("From the actual server console log recorded during testing:")
add_code("[NOTIFY] start 2026-12-08T08:32:52.015Z — Sending SMS for SWP... to smoke@test.com")
add_code("[2026-12-08T08:32:52.016Z] POST / 201 8ms          ← API RESPONDED HERE")
add_code("[NOTIFY] done  2026-12-08T08:32:54.025Z — SMS sent  ← 2 SECONDS LATER")
add_body(
    "The API returned HTTP 201 at 52.016Z — just 1 ms after the event was emitted at 52.015Z. "
    "The notification completed at 54.025Z — exactly 2 seconds after the response. "
    "This confirms the HTTP response was not blocked by the notification."
)

add_heading("10.5 Screenshot – Server Console Log", level=2)
add_placeholder("Start the backend: cd backend && node server.js. "
                "In a separate terminal or Postman, POST /api/v1/parcels (authenticated as customer). "
                "Capture the terminal showing: [NOTIFY] start ... then the POST 201 log line, "
                "then [NOTIFY] done ... appearing ~2 seconds later. "
                "The key evidence is the POST 201 line appearing BETWEEN the two NOTIFY lines.")
add_caption("Figure 6 – Server console showing POST 201 response appearing before [NOTIFY] done.")

add_page_break()

# ══════════════════════════════════════════════════════
# SECTION 11 — LAZY LOADING
# ══════════════════════════════════════════════════════
add_heading("11. Lazy Loading – AgentPanel", level=1)

add_heading("11.1 Implementation", level=2)
add_body(
    "React.lazy() wraps the dynamic import of AgentPanel. Vite detects the dynamic import at build time "
    "and places AgentPanel into a separate chunk. Suspense provides a fallback UI while the chunk loads."
)
add_code("// App.jsx")
add_code("const AgentPanel = lazy(() => import('./pages/AgentPanel.jsx'));")
add_code("")
add_code("<Suspense fallback={<div>Loading Agent Panel...</div>}>")
add_code("  <AgentPanel />")
add_code("</Suspense>")

add_heading("11.2 Vite Build Output (actual)", level=2)
add_body("Confirmed from npm run build in the frontend directory:")
add_code("dist/index.html                       0.33 kB │ gzip:  0.25 kB")
add_code("dist/assets/AgentPanel-CvaOp_fK.js    3.30 kB │ gzip:  1.40 kB  ← separate chunk")
add_code("dist/assets/index-B4yhJJ2K.js       176.69 kB │ gzip: 57.54 kB  ← main bundle")
add_code("✓ built in 374ms")

make_table(
    ["File", "Raw Size", "Gzip Size", "Notes"],
    [
        ["index.html",              "0.33 kB",  "0.25 kB",  "HTML entry"],
        ["AgentPanel-CvaOp_fK.js",  "3.30 kB",  "1.40 kB",  "Agent chunk – loaded on demand"],
        ["index-B4yhJJ2K.js",       "176.69 kB","57.54 kB",  "Main bundle – no AgentPanel code"],
    ],
    col_widths=[2.2, 1.0, 1.0, 2.0]
)

add_heading("11.3 Why This Matters", level=2)
add_body(
    "Without lazy loading, all 180 kB would download on initial page load for every user, including "
    "customers who never visit /agent. With lazy loading, the 3.30 kB AgentPanel chunk is requested "
    "only when an agent navigates to /agent. This reduces initial load time for 100% of users "
    "while adding a negligible delay for the rare agent login."
)

add_heading("11.4 Screenshot – Build Output and Network Tab", level=2)
add_placeholder("Part A: Run 'npm run build' in frontend/. Capture the terminal showing the three output "
                "files with their sizes (index.html, AgentPanel-*.js, index-*.js). \n\n"
                "Part B: Run 'npm run preview' (or dev server). Open Chrome DevTools → Network tab. "
                "Set throttle to Slow 3G. Navigate to http://localhost:5173/login, login as agent, "
                "then navigate to /agent. Capture the Network tab showing AgentPanel-*.js being "
                "downloaded only at the moment of navigation to /agent (not on initial load). "
                "The Suspense fallback text 'Loading Agent Panel...' should briefly appear.")
add_caption("Figure 7 – Build output showing separate AgentPanel chunk (top) and Browser Network tab "
            "under Slow 3G showing chunk loaded only on /agent navigation (bottom).")

add_page_break()

# ══════════════════════════════════════════════════════
# SECTION 12 — TESTING
# ══════════════════════════════════════════════════════
add_heading("12. Testing and Results", level=1)
add_body(
    "All tests below were executed against the running backend (port 5001) and verified with "
    "PowerShell Invoke-RestMethod or Postman. Expected and observed results are documented."
)

add_heading("12.1 Authentication Tests", level=2)
make_table(
    ["#", "Test Case", "Input", "Expected", "Observed", "Pass?"],
    [
        ["1", "Register new customer",        "Valid name/email/password",      "201; role=customer; no password in response", "201; role=customer; password absent", "✓"],
        ["2", "Register duplicate email",     "Existing email",                 "409; 'Email already registered'",             "409; 'Email already registered'",     "✓"],
        ["3", "Register with missing fields", "No password field",              "400; validation message",                    "400; 'name, email, password required'","✓"],
        ["4", "Login valid credentials",      "Correct email+password",         "200; JWT token; user object",                "200; token returned; role correct",   "✓"],
        ["5", "Login wrong password",         "Correct email, wrong password",  "401; 'Invalid credentials'",                 "401; 'Invalid credentials'",          "✓"],
        ["6", "Role always customer on register","Any payload",                 "role field = 'customer'",                   "role = 'customer' always",            "✓"],
    ],
    col_widths=[0.25, 1.5, 1.5, 1.6, 1.6, 0.5]
)

add_heading("12.2 Parcel Booking Tests", level=2)
make_table(
    ["#", "Test Case", "Input", "Expected", "Observed", "Pass?"],
    [
        ["7",  "Book standard parcel 2 kg",  "weight=2, standard",    "201; charge=90 (50+20×2)",      "201; charge=90",   "✓"],
        ["8",  "Book express parcel 5 kg",   "weight=5, express",     "201; charge=225 (150×1.5)",     "201; charge=225",  "✓"],
        ["9",  "Book from inactive hub",     "isOperational=false",   "400; hub not operational",      "400; correct msg", "✓"],
        ["10", "Book with weight > 30",      "weightKg=99",           "400; weight range error",       "400; correct msg", "✓"],
        ["11", "Book without token",         "No Authorization",      "401; no token",                 "401; no token",    "✓"],
        ["12", "Agent tries to book",        "Agent JWT",             "403; Forbidden",                "403; Forbidden",   "✓"],
    ],
    col_widths=[0.25, 1.6, 1.4, 1.5, 1.4, 0.5]
)

add_heading("12.3 Parcel Management Tests", level=2)
make_table(
    ["#", "Test Case", "Expected", "Observed", "Pass?"],
    [
        ["13", "GET /parcels/my returns own parcels with hub populated", "Hub name and city in response",        "originHubId.name present", "✓"],
        ["14", "Cancel booked parcel",                                   "200; status=cancelled",               "200; status=cancelled",    "✓"],
        ["15", "Cancel already-cancelled parcel",                        "400; Only booked parcels can cancel", "400; correct msg",         "✓"],
        ["16", "Cancel another user's parcel",                           "403; Not your parcel",                "403; Not your parcel",     "✓"],
        ["17", "Agent advances status x2",                               "booked→picked_up→in_transit",         "Correct sequence",         "✓"],
        ["18", "Customer tries to advance status",                        "403; Forbidden",                      "403; Forbidden",           "✓"],
        ["19", "Advance status at final (delivered)",                    "400; already at final status",        "400; correct msg",         "✓"],
    ],
    col_widths=[0.25, 2.5, 1.7, 1.5, 0.5]
)

add_heading("12.4 Caching Tests", level=2)
make_table(
    ["#", "Test Case", "Expected X-Cache", "Observed", "Pass?"],
    [
        ["20", "1st GET /hubs",                   "MISS",   "MISS",   "✓"],
        ["21", "2nd GET /hubs",                   "HIT",    "HIT",    "✓"],
        ["22", "3rd GET /hubs",                   "HIT",    "HIT",    "✓"],
        ["23", "PATCH /hubs/:id (toggle)",        "–",      "Cache deleted", "✓"],
        ["24", "GET /hubs after invalidation",    "MISS",   "MISS",   "✓"],
        ["25", "GET /hubs again",                 "HIT",    "HIT",    "✓"],
    ],
    col_widths=[0.25, 2.5, 1.5, 1.5, 0.5]
)

add_heading("12.5 EventEmitter Test", level=2)
make_table(
    ["#", "Test Case", "Expected", "Observed", "Pass?"],
    [
        ["26", "POST /parcels returns before [NOTIFY] done",
               "API 201 timestamp < [NOTIFY] done timestamp",
               "API at :52.016Z; NOTIFY done at :54.025Z (2s later)", "✓"],
    ],
    col_widths=[0.25, 2.2, 2.0, 2.0, 0.5]
)

add_heading("12.6 Input Validation Tests", level=2)
make_table(
    ["#", "Test", "Expected HTTP", "Observed", "Pass?"],
    [
        ["27", "Invalid ObjectId as parcel ID",         "400; Invalid ID format", "400; correct msg", "✓"],
        ["28", "Missing destinationCity",               "400; required",          "400; correct msg", "✓"],
        ["29", "Invalid serviceType ('overnight')",     "400; enum error",        "400; correct msg", "✓"],
        ["30", "No token on protected route",           "401; No token",          "401; correct msg", "✓"],
        ["31", "Unknown route /api/v1/unknown",         "404; Route not found",   "404; correct msg", "✓"],
    ],
    col_widths=[0.25, 2.2, 1.5, 1.5, 0.5]
)

add_page_break()

# ══════════════════════════════════════════════════════
# SECTION 13 — RICHARDSON MATURITY MODEL
# ══════════════════════════════════════════════════════
add_heading("13. Richardson Maturity Model Justification", level=1)
add_body(
    "SwiftParcel operates at Richardson Maturity Model Level 2. Resources are individually addressable "
    "via distinct URIs (/api/v1/parcels, /api/v1/hubs, /api/v1/auth), satisfying Level 1. "
    "HTTP verbs carry semantic meaning — GET retrieves without side effects, POST creates new resources, "
    "and PATCH applies partial updates — satisfying Level 2. "
    "Full Level 3 (HATEOAS) is not implemented: responses do not embed hyperlinks to related "
    "actions or next states. Reaching Level 3 would require the booking response to include a link "
    "to cancel or track the parcel, allowing clients to discover actions without hardcoding URLs."
)

make_table(
    ["RMM Level", "Description", "SwiftParcel Status"],
    [
        ["Level 0 – POX",   "Single endpoint, verbs in body",           "Not applicable – uses proper URIs"],
        ["Level 1 – Resources","Separate URI per resource",             "✓ Implemented – /parcels, /hubs, /auth"],
        ["Level 2 – HTTP Verbs","GET/POST/PATCH/DELETE carry meaning",  "✓ Implemented – correct verbs used"],
        ["Level 3 – HATEOAS", "Responses contain hypermedia links",     "✗ Not implemented"],
    ],
    col_widths=[1.5, 2.6, 2.1]
)

# ══════════════════════════════════════════════════════
# SECTION 14 — SCALING ANALYSIS
# ══════════════════════════════════════════════════════
add_heading("14. Scaling Analysis – Three Backend Instances", level=1)
add_body(
    "Deploying three instances of SwiftParcel behind a load balancer exposes two architectural problems "
    "with the current in-process design."
)

add_heading("14.1 Cache Inconsistency", level=2)
add_body(
    "node-cache is an in-process, in-memory store local to each server instance. Each instance holds "
    "its own independent copy of hubs:all. If an agent toggles hub availability and the PATCH request "
    "lands on instance A, only instance A's cache is invalidated. Instances B and C continue serving "
    "the stale cached value until their TTL expires (up to 60 seconds). "
    "Solution: replace node-cache with Redis, a shared external cache that all three instances query. "
    "Cache invalidation on any instance will propagate to all others."
)

add_heading("14.2 Event-Driven Notification Scope", level=2)
add_body(
    "Node.js EventEmitter is process-local. A parcel-booked event emitted on instance B is handled "
    "only by instance B's listener. If the notification worker is running on a different process "
    "(or if only some instances have the listener), events will be lost or duplicated. "
    "Solution: replace the EventEmitter with a shared message broker such as RabbitMQ or Redis Pub/Sub. "
    "Any instance publishes the parcel-booked message to the broker queue; a dedicated worker service "
    "consumes it once regardless of which instance originated the booking."
)

add_heading("14.3 Statelessness", level=2)
add_body(
    "The Express API layer itself is already stateless — JWT carries all session information and no "
    "server-side session store is used. This means the API pods scale horizontally without modification "
    "once the cache and event bus are externalised. Any instance can handle any request."
)

make_table(
    ["Component", "Current Design", "Problem at 3 Instances", "Required Fix"],
    [
        ["Hub cache",         "node-cache (in-process)",   "Stale reads after invalidation on sibling instance", "Redis (shared external cache)"],
        ["Notifications",     "EventEmitter (in-process)", "Events lost if worker not on same process",          "RabbitMQ / Redis Pub/Sub"],
        ["Session/Auth",      "JWT (stateless)",           "No problem – stateless by design",                   "No change needed"],
        ["Database",          "MongoDB (external)",        "No problem – already shared",                        "No change needed"],
    ],
    col_widths=[1.3, 1.6, 2.0, 1.4]
)

add_page_break()

# ══════════════════════════════════════════════════════
# SECTION 15 — CONCLUSION
# ══════════════════════════════════════════════════════
add_heading("15. Conclusion", level=1)
add_body(
    "SwiftParcel successfully demonstrates a production-grade full-stack web application covering "
    "all practical examination requirements. The key implementation achievements are:"
)
achievements = [
    "Three MongoDB collections with Mongoose schemas, field validation, pre-save hooks, population, and compound indexing.",
    "JWT-based authentication with bcrypt hashing; passwords never exposed in responses; role-based access control via dedicated middleware.",
    "Eight RESTful API endpoints with proper HTTP status codes, structured JSON responses, and input validation at middleware level.",
    "Backend-only charge calculation using the specified formula; frontend mirrors it for live preview only.",
    "node-cache with 60-second TTL, X-Cache headers, and automatic cache invalidation on hub update.",
    "Asynchronous EventEmitter notification where the API response precedes the notification by exactly 2 seconds — confirmed with log timestamps.",
    "React.lazy() with Suspense producing a 3.30 kB AgentPanel chunk separate from the 176.69 kB main bundle.",
    "All APIs tested with actual PowerShell/Postman requests; results documented with real observed values.",
]
for a in achievements:
    add_bullet(a)

add_body(
    "The scaling analysis identifies the two key limitations of the current in-process design — "
    "node-cache inconsistency and EventEmitter locality — and prescribes Redis and a message broker "
    "as the path to production-grade horizontal scaling. The API layer requires no changes as it is "
    "already stateless."
)

doc.add_paragraph()
hr()
doc.add_paragraph()
p_final = doc.add_paragraph()
p_final.alignment = WD_ALIGN_PARAGRAPH.CENTER
r_final = p_final.add_run("SwiftParcel | ITUE301 Practical Examination | 24AIML013 | Ayushi Hirpara | CHARUSAT – CSPIT | December 2026")
r_final.font.name  = BODY_FONT
r_final.font.size  = Pt(9)
r_final.font.color.rgb = MID_GRAY
r_final.font.italic = True

# ──────────────────────────────────────────────────────
# SAVE
# ──────────────────────────────────────────────────────
output_path = r"c:\Users\Administrator\Desktop\24AIML013\24AIML013_SetA_Report.docx"
doc.save(output_path)
print(f"SUCCESS: {output_path}")
