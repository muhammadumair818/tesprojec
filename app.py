import csv
import io
import os
import secrets
import sqlite3
import time
from contextlib import closing
from datetime import datetime, timedelta, timezone
from urllib.parse import quote
import streamlit as st

# ==========================================
# CONFIGURATION & CONSTANTS
# ==========================================
NAME = "Al-Shifa Medical Center"
TAGLINE = "Trusted healthcare in Swabi — reserve your appointment online and skip the waiting room."
ADDRESS = "Main Mardan Road, Swabi, Khyber Pakhtunkhwa"
SUPPORT = "03130380173"   # Easypaisa + WhatsApp
ADMIN_EMAIL = "admin@gmail.com"
ADMIN_PASS = "admin1234"
WEEK_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
PKT = timezone(timedelta(hours=5))
DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "clinic.db")

st.set_page_config(
    page_title=f"{NAME} | Online Appointment Portal",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==========================================
# HIGH-CONTRAST LIGHT THEME CSS (NAVY & TEAL)
# ==========================================
st.markdown("""
<style>
    /* 1. Force Light Background Everywhere */
    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stHeader"],
    [data-testid="stToolbar"] {
        background-color: #f4f7f9 !important;
        color: #0f172a !important;
    }

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 3rem;
        max-width: 1200px;
    }

    /* 2. Headings, Paragraphs, Labels */
    .stApp h1, .stApp h2, .stApp h3, .stApp h4,
    .stApp p, .stApp label, .stApp span {
        color: #0f172a;
    }

    /* 3. Sidebar (Deep Navy) */
    section[data-testid="stSidebar"] {
        background-color: #0f172a !important;
    }
    section[data-testid="stSidebar"] * {
        color: #f1f5f9 !important;
    }
    section[data-testid="stSidebar"] hr {
        border-color: rgba(148, 163, 184, 0.25) !important;
    }

    /* 4. Inputs, Selectboxes, Dropdown Popovers (Fix Black Boxes) */
    [data-testid="stTextInput"] input,
    [data-testid="stNumberInput"] input,
    [data-testid="stDateInput"] input,
    [data-baseweb="input"] > div,
    [data-baseweb="base-input"] {
        background-color: #ffffff !important;
        color: #0f172a !important;
        -webkit-text-fill-color: #0f172a !important;
        border-color: #cbd5e1 !important;
        border-radius: 8px !important;
    }
    [data-baseweb="select"] > div {
        background-color: #ffffff !important;
        color: #0f172a !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 8px !important;
    }
    [data-baseweb="select"] span,
    [data-baseweb="select"] div {
        color: #0f172a !important;
    }
    [data-baseweb="select"] svg {
        fill: #334155 !important;
    }
    [data-baseweb="popover"] ul,
    [data-baseweb="menu"],
    ul[role="listbox"] {
        background-color: #ffffff !important;
        border: 1px solid #cbd5e1 !important;
    }
    ul[role="listbox"] li,
    [data-baseweb="menu"] li {
        background-color: #ffffff !important;
        color: #0f172a !important;
    }
    ul[role="listbox"] li:hover,
    [data-baseweb="menu"] li:hover {
        background-color: #f0fdfa !important;
        color: #0f766e !important;
    }

    /* 5. All Buttons (Primary, Secondary, Form Submit, Link, Download) */
    .stButton > button,
    .stFormSubmitButton > button,
    .stDownloadButton > button {
        background-color: #ffffff !important;
        color: #0f172a !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
    }
    .stButton > button:hover,
    .stFormSubmitButton > button:hover,
    .stDownloadButton > button:hover {
        border-color: #0f766e !important;
        color: #0f766e !important;
        background-color: #f0fdfa !important;
    }
    .stButton > button[kind="primary"],
    .stFormSubmitButton > button[kind="primary"],
    .stLinkButton > a {
        background-color: #0f766e !important;
        border: 1px solid #0f766e !important;
        color: #ffffff !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
    }
    .stButton > button[kind="primary"] *,
    .stFormSubmitButton > button[kind="primary"] *,
    .stLinkButton > a * {
        color: #ffffff !important;
    }
    .stButton > button[kind="primary"]:hover,
    .stFormSubmitButton > button[kind="primary"]:hover,
    .stLinkButton > a:hover {
        background-color: #115e59 !important;
        border-color: #115e59 !important;
    }

    /* 6. Alert Boxes (Success, Info, Warning, Error) — High Contrast Fix */
    [data-testid="stAlert"] {
        border-radius: 10px !important;
        border: 1px solid #cbd5e1 !important;
    }
    [data-testid="stAlert"] p,
    [data-testid="stAlert"] span,
    [data-testid="stAlert"] strong {
        color: #0f172a !important;
    }
    div[data-testid="stAlert"]:has(div[class*="success"]),
    .element-container .stSuccess {
        background-color: #ecfdf5 !important;
        border: 1px solid #6ee7b7 !important;
    }
    div[data-testid="stAlert"] > div {
        background-color: #e0f2fe !important;
        color: #0f172a !important;
        border-radius: 10px !important;
    }

    /* 7. Tabs styling */
    button[data-baseweb="tab"] p {
        color: #475569 !important;
        font-weight: 600 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] p {
        color: #0f766e !important;
        font-weight: 700 !important;
    }

    /* 8. Hero Banner — Explicit White Text */
    .hero-card {
        background: linear-gradient(135deg, #0f172a 0%, #0f766e 60%, #059669 100%);
        padding: 2.4rem 2.6rem;
        border-radius: 18px;
        margin-bottom: 1.6rem;
        box-shadow: 0 16px 32px -12px rgba(15, 23, 42, 0.25);
    }
    .hero-card, .hero-card p, .hero-card div, .hero-card span {
        color: #ffffff !important;
    }
    .hero-badge {
        display: inline-block;
        background: rgba(255, 255, 255, 0.16);
        border: 1px solid rgba(255, 255, 255, 0.30);
        padding: 0.28rem 0.85rem;
        border-radius: 999px;
        font-size: 0.82rem;
        font-weight: 600;
        margin-bottom: 0.9rem;
    }
    .hero-title {
        font-size: 2.25rem;
        font-weight: 800;
        margin: 0 0 0.45rem 0;
        letter-spacing: -0.02em;
        line-height: 1.15;
    }
    .hero-sub {
        font-size: 1.05rem;
        opacity: 0.95;
        margin: 0;
        max-width: 680px;
        line-height: 1.55;
    }

    /* 9. Metric Cards */
    div[data-testid="stMetric"] {
        background: #ffffff !important;
        border: 1px solid #e2e8f0 !important;
        border-left: 4px solid #0f766e !important;
        border-radius: 12px !important;
        padding: 1rem 1.25rem !important;
        box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04) !important;
    }
    div[data-testid="stMetricLabel"] p {
        color: #475569 !important;
        font-weight: 600 !important;
    }
    div[data-testid="stMetricValue"] {
        color: #0f172a !important;
        font-weight: 800 !important;
    }

    /* 10. Doctor Cards */
    .doc-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-top: 4px solid #0f766e;
        border-radius: 14px;
        padding: 1.35rem;
        margin-bottom: 0.7rem;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.04);
    }
    .doc-name { font-size: 1.15rem; font-weight: 700; color: #0f172a !important; margin: 0; }
    .doc-spec { font-size: 0.84rem; color: #0f766e !important; font-weight: 700; text-transform: uppercase; letter-spacing: 0.04em; margin: 0.2rem 0 0.8rem 0; }
    .doc-meta { font-size: 0.9rem; color: #475569 !important; margin: 0.25rem 0; }

    /* 11. Info Step Cards */
    .info-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 1.25rem 1.35rem;
        height: 100%;
        color: #0f172a !important;
    }
    .info-num {
        display: inline-block;
        width: 28px; height: 28px; line-height: 28px; text-align: center;
        background: #0f766e; color: #ffffff !important;
        border-radius: 50%; font-weight: 700; font-size: 0.85rem; margin-bottom: 0.6rem;
    }

    /* 12. Status Badges & Slip */
    .badge { display: inline-block; padding: 0.24rem 0.72rem; border-radius: 999px; font-size: 0.76rem; font-weight: 700; }
    .badge-verified   { background: #dcfce7; color: #166534 !important; border: 1px solid #86efac; }
    .badge-unverified { background: #fef3c7; color: #92400e !important; border: 1px solid #fcd34d; }
    .badge-cancelled  { background: #fee2e2; color: #991b1b !important; border: 1px solid #fca5a5; }
    .slip-card {
        background: #ffffff;
        border: 2px solid #0f766e;
        border-radius: 16px;
        padding: 1.75rem 2rem;
        box-shadow: 0 10px 26px -8px rgba(15, 23, 42, 0.10);
        margin-bottom: 1rem;
    }
    .slip-header {
        display: flex; justify-content: space-between; align-items: center;
        border-bottom: 1.5px dashed #cbd5e1; padding-bottom: 1rem; margin-bottom: 1.1rem;
    }
    .token-big { font-size: 2.5rem; font-weight: 800; color: #0f766e !important; line-height: 1; }
    .step-box {
        background: #f0fdfa; border-left: 4px solid #0f766e;
        border-radius: 10px; padding: 1rem 1.2rem; margin: 0.85rem 0;
        font-size: 0.94rem; color: #0f172a !important; line-height: 1.6;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# DATABASE HELPERS
# ==========================================
def now():
    return datetime.now(PKT)

def query(sql, args=()):
    with closing(sqlite3.connect(DB, timeout=10)) as c, c:
        c.row_factory = sqlite3.Row
        return [dict(r) for r in c.execute(sql, args).fetchall()]

def init():
    with closing(sqlite3.connect(DB)) as c, c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS doctors(
            id INTEGER PRIMARY KEY,
            name TEXT,
            specialty TEXT,
            start TEXT,
            minutes INT,
            daily_limit INT,
            fee INT,
            active INT DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS bookings(
            id INTEGER PRIMARY KEY,
            code TEXT UNIQUE,
            doctor_id INT,
            day TEXT,
            token INT,
            time TEXT,
            patient TEXT,
            age INT,
            phone TEXT,
            fee INT,
            trx TEXT,
            notes TEXT,
            status TEXT,
            created TEXT
        );
        CREATE TABLE IF NOT EXISTS weekly_schedule(
            doctor_id INT,
            weekday TEXT,
            available INT DEFAULT 1,
            PRIMARY KEY (doctor_id, weekday)
        );
        CREATE UNIQUE INDEX IF NOT EXISTS one_token
            ON bookings(doctor_id, day, token) WHERE status != 'Cancelled';
        """)
        cols = [r[1] for r in c.execute("PRAGMA table_info(bookings)").fetchall()]
        if "notes" not in cols:
            c.execute("ALTER TABLE bookings ADD COLUMN notes TEXT DEFAULT ''")
        c.execute("UPDATE bookings SET status='Unverified' WHERE status IN ('Unpaid','Pending')")
        c.execute("UPDATE bookings SET status='Verified' WHERE status='Confirmed'")

        if not c.execute("SELECT 1 FROM doctors").fetchone():
            c.executemany(
                "INSERT INTO doctors(name, specialty, start, minutes, daily_limit, fee) VALUES(?,?,?,?,?,?)",
                [
                    ("Dr. Tariq Mahmood", "General Physician", "10:00", 15, 16, 1000),
                    ("Dr. Ayesha Khattak", "Child Specialist", "15:00", 15, 16, 1200),
                    ("Dr. Kamran Yousafzai", "Skin Specialist", "17:00", 15, 16, 1500),
                ],
            )
        # Ensure every doctor has a weekly_schedule row for Mon-Sat
        doc_ids = [r[0] for r in c.execute("SELECT id FROM doctors").fetchall()]
        for did in doc_ids:
            for wd in WEEK_DAYS:
                c.execute(
                    "INSERT OR IGNORE INTO weekly_schedule(doctor_id, weekday, available) VALUES(?,?,1)",
                    (did, wd),
                )

def next_date_for_weekday(weekday_name):
    today = now().date()
    for i in range(7):
        d = today + timedelta(days=i)
        if d.strftime("%A") == weekday_name:
            return d
    return today

def doctors_for_weekday(weekday_name):
    return query(
        """SELECT d.* FROM doctors d
           JOIN weekly_schedule w ON w.doctor_id = d.id
           WHERE d.active=1 AND w.weekday=? AND w.available=1
           ORDER BY d.id""",
        (weekday_name,),
    )

def days():
    all_days = [now().date() + timedelta(i) for i in range(8)]
    return [d for d in all_days if d.weekday() != 6]

def nice_day(d):
    return d.strftime("%A")  # Day name only

def free_slots(doc, day):
    used = {
        r["token"]
        for r in query(
            "SELECT token FROM bookings WHERE doctor_id=? AND day=? AND status!='Cancelled'",
            (doc["id"], day.isoformat()),
        )
    }
    start = datetime.combine(day, datetime.strptime(doc["start"], "%H:%M").time(), PKT)
    slots = (
        (n, start + timedelta(minutes=(n - 1) * doc["minutes"]))
        for n in range(1, doc["daily_limit"] + 1)
    )
    return [(n, t.strftime("%I:%M %p")) for n, t in slots if n not in used and t > now()]

def book_token(doc, day, patient, age, phone, notes=""):
    with closing(sqlite3.connect(DB, timeout=10, isolation_level=None)) as c:
        c.execute("BEGIN IMMEDIATE")
        slots = free_slots(doc, day)
        unverified_cnt = c.execute(
            "SELECT COUNT(*) FROM bookings WHERE phone=? AND status='Unverified'",
            (phone,),
        ).fetchone()[0]
        if not slots:
            c.execute("ROLLBACK")
            return None, "All tokens are booked for this doctor and day."
        if unverified_cnt >= 3:
            c.execute("ROLLBACK")
            return None, "This mobile number already has 3 unverified bookings. Please verify on WhatsApp first."

        code = secrets.token_urlsafe(6).upper()
        c.execute(
            """INSERT INTO bookings(code, doctor_id, day, token, time, patient, age, phone, fee, notes, status, created)
               VALUES(?,?,?,?,?,?,?,?,?,?,'Unverified',?)""",
            (code, doc["id"], day.isoformat(), slots[0][0], slots[0][1], patient, age, phone, doc["fee"], notes, now().isoformat()),
        )
        c.execute("COMMIT")
        return code, ""

def status_badge(status):
    cls = {"Verified": "badge-verified", "Unverified": "badge-unverified", "Cancelled": "badge-cancelled"}.get(status, "badge-unverified")
    return f'<span class="badge {cls}">{status.upper()}</span>'

# ==========================================
# REUSABLE DIGITAL SLIP COMPONENT
# ==========================================
def render_slip(code):
    rows = query(
        "SELECT b.*, d.name doctor, d.specialty FROM bookings b JOIN doctors d ON d.id=b.doctor_id WHERE b.code=?",
        (code,),
    )
    if not rows:
        return
    b = rows[0]

    st.markdown(f"""
    <div class="slip-card">
        <div class="slip-header">
            <div>
                <div style="font-size:0.78rem;color:#64748b;font-weight:700;text-transform:uppercase;">{NAME} • Digital Appointment Slip</div>
                <div style="font-size:1.35rem;font-weight:800;color:#0f172a;margin-top:3px;">{b['patient']} ({b['age']} yrs)</div>
                <div style="font-size:0.94rem;color:#475569;">{b['doctor']} — {b['specialty']}</div>
            </div>
            <div style="text-align:right;">
                <div class="token-big">#{b['token']}</div>
                <div style="margin-top:6px;">{status_badge(b['status'])}</div>
            </div>
        </div>
        <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:1rem;font-size:0.94rem;color:#334155;">
            <div><span style="color:#64748b;font-size:0.82rem;">Date</span><br><b>{b['day']}</b></div>
            <div><span style="color:#64748b;font-size:0.82rem;">Estimated Time</span><br><b>{b['time']}</b></div>
            <div><span style="color:#64748b;font-size:0.82rem;">Consultation Fee</span><br><b>Rs. {b['fee']:,}</b></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    c1, c2 = st.columns([1.2, 1])
    with c1:
        st.caption("Reference Booking Code (include this on WhatsApp):")
        st.code(b["code"], language=None)
    with c2:
        if b.get("notes"):
            st.caption("Visit Reason / Notes:")
            st.info(b["notes"])

    if b["status"] == "Verified":
        st.success("✅ Your payment and appointment are **Verified**. Please arrive 10 minutes before your slot time.")
    elif b["status"] == "Cancelled":
        st.error("❌ This appointment has been **Cancelled**.")
    else:
        st.markdown(f"""
        <div class="step-box">
            <b>Current Status: UNVERIFIED</b><br>
            1. Transfer <b>Rs. {b['fee']:,}</b> via Easypaisa to <b>{SUPPORT}</b>.<br>
            2. Take a screenshot of the payment receipt.<br>
            3. Click below to send your <b>screenshot & booking details on WhatsApp</b>.<br>
            Our admin will verify your payment and confirm your booking.
        </div>
        """, unsafe_allow_html=True)
        msg = (
            f"Assalam-o-Alaikum, {NAME}\n"
            f"Please verify my appointment:\n"
            f"Booking Code: {b['code']}\n"
            f"Token: #{b['token']}\n"
            f"Patient: {b['patient']} ({b['age']} yrs)\n"
            f"Phone: {b['phone']}\n"
            f"Doctor: {b['doctor']}\n"
            f"Date/Time: {b['day']} at {b['time']}\n"
            f"Fee: Rs. {b['fee']}\n"
            f"I am attaching my Easypaisa payment screenshot."
        )
        st.link_button(
            "📲 Send Payment Screenshot & Details on WhatsApp",
            f"https://wa.me/92{SUPPORT[1:]}?text={quote(msg)}",
            type="primary",
            use_container_width=True,
        )

# ==========================================
# PAGES
# ==========================================
def home_page():
    st.markdown(f"""
    <div class="hero-card">
        <div class="hero-badge">📍 {ADDRESS}</div>
        <div class="hero-title">Good care, without the long wait.</div>
        <p class="hero-sub">{TAGLINE}</p>
    </div>
    """, unsafe_allow_html=True)

    today_name = now().strftime("%A")
    default_idx = WEEK_DAYS.index(today_name) if today_name in WEEK_DAYS else 0
    selected_weekday = st.selectbox("Select Day to Check Doctor Schedules", WEEK_DAYS, index=default_idx)
    target_date = next_date_for_weekday(selected_weekday)
    docs = doctors_for_weekday(selected_weekday)

    m1, m2 = st.columns(2)
    m1.metric(f"Doctors on {selected_weekday}", len(docs))
    m2.metric("Clinic Hours", "9 AM – 9 PM")

    st.markdown(f"### 👨‍⚕️ Specialists Available on {selected_weekday}")
    if not docs:
        st.info(f"No doctors are scheduled for {selected_weekday}. Please select another day.")
    else:
        cols = st.columns(3)
        for idx, d in enumerate(docs):
            slots = free_slots(d, target_date)
            remaining = len(slots)
            limit = max(d["daily_limit"], 1)
            pct = min(max(remaining / limit, 0.0), 1.0)
            start_fmt = datetime.strptime(d["start"], "%H:%M").strftime("%I:%M %p")

            with cols[idx % 3]:
                st.markdown(f"""
                <div class="doc-card">
                    <p class="doc-name">{d['name']}</p>
                    <p class="doc-spec">{d['specialty']}</p>
                    <p class="doc-meta">🕒 Starts at <b>{start_fmt}</b> ({d['minutes']} min/patient)</p>
                    <p class="doc-meta">💳 Fee: <b>Rs. {d['fee']:,}</b></p>
                </div>
                """, unsafe_allow_html=True)
                st.progress(pct, text=f"{remaining} / {d['daily_limit']} slots left")
                if slots:
                    if st.button(f"Book Now (Next: {slots[0][1]})", key=f"quick_{d['id']}", type="primary", use_container_width=True):
                        st.session_state.preselected_doc = d["id"]
                        st.session_state.nav = "Book Appointment"
                        st.rerun()
                else:
                    st.error("Fully booked for this day.")

    st.markdown("### How Online Booking Works")
    h1, h2, h3 = st.columns(3)
    with h1:
        st.markdown("""
        <div class="info-card">
            <div class="info-num">1</div><br>
            <b>Submit Appointment</b><br>
            <span style="color:#475569;font-size:0.9rem;">Fill in patient details and reserve your token. Your booking starts as <b>Unverified</b>.</span>
        </div>
        """, unsafe_allow_html=True)
    with h2:
        st.markdown("""
        <div class="info-card">
            <div class="info-num">2</div><br>
            <b>Pay & Send Screenshot</b><br>
            <span style="color:#475569;font-size:0.9rem;">Pay via Easypaisa and send your payment screenshot with booking details on WhatsApp.</span>
        </div>
        """, unsafe_allow_html=True)
    with h3:
        st.markdown("""
        <div class="info-card">
            <div class="info-num">3</div><br>
            <b>Get Verified & Visit</b><br>
            <span style="color:#475569;font-size:0.9rem;">Our admin verifies your payment and confirms your token so you can visit right on time.</span>
        </div>
        """, unsafe_allow_html=True)

def booking_page():
    st.title("📅 Book Appointment")
    all_docs = query("SELECT * FROM doctors WHERE active=1")
    if not all_docs:
        st.warning("No doctors are currently available for booking.")
        return

    day = st.selectbox("Choose Day", days(), format_func=nice_day)
    day_name = day.strftime("%A")
    docs = doctors_for_weekday(day_name)

    if not docs:
        st.warning(f"No doctors are scheduled on {day_name}. Please select another day.")
        return

    pre_idx = 0
    if "preselected_doc" in st.session_state:
        for i, d in enumerate(docs):
            if d["id"] == st.session_state.preselected_doc:
                pre_idx = i
                break

    col_form, col_info = st.columns([1.45, 1], gap="large")
    with col_form:
        doc = st.selectbox(
            "Choose Specialist",
            docs,
            index=pre_idx,
            format_func=lambda d: f"{d['name']} — {d['specialty']} (Rs. {d['fee']:,})",
        )
        slots = free_slots(doc, day)
        if not slots:
            st.error(f"No tokens left for {doc['name']} on {day_name}. Please choose another day.")
            return

        with st.form("book_form", clear_on_submit=False):
            st.markdown("#### Patient Details")
            patient = st.text_input("Full Name *", max_chars=60, placeholder="e.g., Ali Khan")
            c_age, c_phone = st.columns([1, 2])
            age = c_age.number_input("Age *", min_value=0, max_value=120, value=None, step=1)
            phone = c_phone.text_input("Mobile Number (WhatsApp) *", max_chars=11, placeholder="03XXXXXXXXX")
            notes = st.text_input("Reason for Visit / Symptoms (Optional)", max_chars=140, placeholder="e.g., Fever, follow-up checkup")

            if st.form_submit_button("🎟️ Submit Appointment Request", type="primary", use_container_width=True):
                if not patient.strip() or age is None or not (phone.isdigit() and len(phone) == 11 and phone.startswith("03")):
                    st.error("Please enter a valid patient name, age, and 11-digit mobile number starting with 03.")
                else:
                    code, err = book_token(doc, day, patient.strip(), int(age), phone, notes.strip())
                    if err:
                        st.error(err)
                    else:
                        st.session_state.last_code = code
                        st.success("Appointment submitted as **Unverified**! Please send your payment screenshot on WhatsApp to verify.")

    with col_info:
        with st.container(border=True):
            st.markdown("#### Appointment Summary")
            st.metric("Next Token Number", f"#{slots[0][0]}", f"Est. Time: {slots[0][1]}")
            st.write(f"**Day:** {day_name}")
            st.write(f"**Doctor:** {doc['name']}")
            st.write(f"**Specialty:** {doc['specialty']}")
            st.write(f"**Fee:** Rs. {doc['fee']:,}")
            st.write("**Initial Status:** Unverified")

    if "last_code" in st.session_state:
        st.divider()
        st.subheader("Your Appointment Slip")
        render_slip(st.session_state.last_code)

def admin_page():
    st.title("🛡️ Admin Dashboard")

    if not st.session_state.get("admin"):
        st.write("Sign in to verify patient payments, view all-day records, and manage the weekly doctor timetable.")
        c_left, _ = st.columns([1.2, 1])
        with c_left:
            with st.container(border=True):
                with st.form("admin_login"):
                    email = st.text_input("Admin Email", placeholder="abc@gmail.com")
                    typed = st.text_input("Password", type="password", placeholder="Enter password")
                    if st.form_submit_button("Sign In", type="primary", use_container_width=True):
                        email_ok = secrets.compare_digest(email.strip().lower().encode(), ADMIN_EMAIL.encode())
                        pass_ok = secrets.compare_digest(typed.encode(), ADMIN_PASS.encode())
                        if email_ok and pass_ok:
                            st.session_state.admin = True
                            st.rerun()
                        time.sleep(1)
                        st.error("Invalid email or password.")
        return

    top_l, top_r = st.columns([5, 1])
    top_l.caption(f"Signed in as **{ADMIN_EMAIL}** • {now().strftime('%A, %d %B %Y • %I:%M %p PKT')}")
    if top_r.button("Logout", use_container_width=True):
        st.session_state.admin = False
        st.rerun()

    tab_appts, tab_week, tab_docs = st.tabs([
        "📋 All Appointments & Verification",
        "🗓️ Weekly Timetable",
        "👨‍⚕️ Manage Doctors",
    ])

    with tab_appts:
        f1, f2, f3, f4 = st.columns([1.1, 1.1, 1.1, 1.5])
        view_mode = f1.selectbox("Date Scope", ["All Dates (Full History)", "Single Date"])
        selected_day = None
        if view_mode == "Single Date":
            selected_day = f2.date_input("Choose Date", now().date())
        else:
            f2.write("")
            f2.caption("Showing all stored records across every day.")
        status_filter = f3.selectbox("Status Filter", ["All", "Unverified", "Verified", "Cancelled"])
        search_q = f4.text_input("Search Patient / Phone / Code", placeholder="Type to search...")

        if view_mode == "Single Date" and selected_day:
            rows = query(
                """SELECT b.id, b.code, b.day, d.name doctor, b.token, b.time, b.patient, b.age, b.phone,
                          b.fee, b.notes, b.status, b.created
                   FROM bookings b JOIN doctors d ON d.id=b.doctor_id
                   WHERE b.day=? ORDER BY b.day DESC, d.id, b.token""",
                (selected_day.isoformat(),),
            )
        else:
            rows = query(
                """SELECT b.id, b.code, b.day, d.name doctor, b.token, b.time, b.patient, b.age, b.phone,
                          b.fee, b.notes, b.status, b.created
                   FROM bookings b JOIN doctors d ON d.id=b.doctor_id
                   ORDER BY b.day DESC, b.id DESC"""
            )

        verified_rev = sum(r["fee"] for r in rows if r["status"] == "Verified")
        unverified_cnt = sum(1 for r in rows if r["status"] == "Unverified")
        verified_cnt = sum(1 for r in rows if r["status"] == "Verified")

        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Total Records", len(rows))
        k2.metric("Unverified", unverified_cnt)
        k3.metric("Verified", verified_cnt)
        k4.metric("Verified Revenue", f"Rs. {verified_rev:,}")

        filtered = rows
        if status_filter != "All":
            filtered = [r for r in filtered if r["status"] == status_filter]
        if search_q.strip():
            q = search_q.strip().lower()
            filtered = [
                r for r in filtered
                if q in r["patient"].lower() or q in r["phone"] or q in r["code"].lower() or q in r["doctor"].lower() or q in r["day"]
            ]

        if not filtered:
            st.info("No appointments found matching your filter.")
        else:
            st.dataframe(
                [
                    {
                        "Date": r["day"], "Token": f"#{r['token']}", "Time": r["time"], "Code": r["code"],
                        "Patient": r["patient"], "Age": r["age"], "Phone": r["phone"], "Doctor": r["doctor"],
                        "Fee (Rs.)": r["fee"], "Status": r["status"], "Notes": r["notes"] or "-",
                    }
                    for r in filtered
                ],
                hide_index=True,
                use_container_width=True,
            )

            buf = io.StringIO()
            writer = csv.DictWriter(buf, fieldnames=list(filtered[0].keys()))
            writer.writeheader()
            writer.writerows(filtered)
            st.download_button(
                "⬇️ Export Records to CSV",
                buf.getvalue(),
                file_name=f"alshifa_records_{'all_days' if view_mode.startswith('All') else selected_day.isoformat()}.csv",
                mime="text/csv",
            )

            st.divider()
            st.markdown("#### Verify or Update Appointment")
            pick = st.selectbox(
                "Select booking",
                filtered,
                format_func=lambda r: f"[{r['status'].upper()}] {r['day']} | {r['doctor']} #{r['token']} — {r['patient']} ({r['phone']}) | Code: {r['code']}",
            )
            a1, a2, a3 = st.columns(3)
            if a1.button("✅ Verify Payment", type="primary", use_container_width=True):
                query("UPDATE bookings SET status='Verified' WHERE id=?", (pick["id"],))
                st.success(f"Verified booking {pick['code']} ({pick['patient']}).")
                st.rerun()
            if a2.button("⏳ Set Unverified", use_container_width=True):
                query("UPDATE bookings SET status='Unverified' WHERE id=?", (pick["id"],))
                st.rerun()
            if a3.button("❌ Cancel Booking", use_container_width=True):
                query("UPDATE bookings SET status='Cancelled' WHERE id=?", (pick["id"],))
                st.rerun()

    with tab_week:
        st.subheader("Weekly Doctor Timetable")
        st.caption("View and update which doctors are available on each day of the week.")
        docs = query("SELECT * FROM doctors ORDER BY id")
        sched_rows = query("SELECT doctor_id, weekday, available FROM weekly_schedule")
        sched_map = {(r["doctor_id"], r["weekday"]): bool(r["available"]) for r in sched_rows}

        # Read-only overview table
        overview = []
        for d in docs:
            row = {"Doctor": d["name"], "Specialty": d["specialty"]}
            for wd in WEEK_DAYS:
                row[wd[:3]] = "✅ Yes" if sched_map.get((d["id"], wd), True) else "❌ Off"
            overview.append(row)
        st.dataframe(overview, hide_index=True, use_container_width=True)

        st.markdown("#### Update Weekly Schedule")
        with st.form("weekly_timetable_form"):
            updates = []
            for d in docs:
                st.markdown(f"**{d['name']}** — {d['specialty']}")
                cols = st.columns(6)
                for idx, wd in enumerate(WEEK_DAYS):
                    checked = cols[idx].checkbox(
                        wd[:3],
                        value=sched_map.get((d["id"], wd), True),
                        key=f"wk_{d['id']}_{wd}",
                    )
                    updates.append((int(checked), d["id"], wd))
            if st.form_submit_button("💾 Save Weekly Timetable", type="primary"):
                with closing(sqlite3.connect(DB)) as c, c:
                    c.executemany(
                        "INSERT OR REPLACE INTO weekly_schedule(available, doctor_id, weekday) VALUES(?,?,?)",
                        updates,
                    )
                st.success("Weekly timetable updated successfully!")
                st.rerun()

    with tab_docs:
        docs = query("SELECT * FROM doctors")
        d = st.selectbox(
            "Select Doctor to Edit or Add New",
            docs + [{}],
            format_func=lambda x: f"{x['name']} ({'Active' if x['active'] else 'Hidden'})" if x else "➕ Add New Doctor",
        )
        with st.form(f"doc_form_{d.get('id', 'new')}"):
            c1, c2 = st.columns(2)
            name = c1.text_input("Doctor Name", d.get("name", ""))
            spec = c2.text_input("Specialty", d.get("specialty", ""))
            c3, c4, c5, c6 = st.columns(4)
            start = c3.text_input("Start Time (24h)", d.get("start", "10:00"))
            minutes = c4.number_input("Min / Patient", 5, 120, d.get("minutes", 15))
            limit = c5.number_input("Daily Limit", 1, 200, d.get("daily_limit", 16))
            fee = c6.number_input("Fee (Rs.)", 0, 100000, d.get("fee", 1000))
            active = st.checkbox("Available for Online Booking", bool(d.get("active", 1)))

            if st.form_submit_button("Save Doctor Details", type="primary"):
                try:
                    datetime.strptime(start, "%H:%M")
                except ValueError:
                    st.error("Use 24-hour format like 10:00 or 15:30.")
                    return
                if not name.strip():
                    st.error("Doctor name is required.")
                    return
                vals = (name.strip(), spec.strip(), start, minutes, limit, fee, int(active))
                if d:
                    query(
                        "UPDATE doctors SET name=?, specialty=?, start=?, minutes=?, daily_limit=?, fee=?, active=? WHERE id=?",
                        vals + (d["id"],),
                    )
                else:
                    with closing(sqlite3.connect(DB)) as c, c:
                        cur = c.execute(
                            "INSERT INTO doctors(name, specialty, start, minutes, daily_limit, fee, active) VALUES(?,?,?,?,?,?,?)",
                            vals,
                        )
                        new_id = cur.lastrowid
                        for wd in WEEK_DAYS:
                            c.execute(
                                "INSERT OR IGNORE INTO weekly_schedule(doctor_id, weekday, available) VALUES(?,?,1)",
                                (new_id, wd),
                            )
                st.success("Doctor details saved.")
                st.rerun()

# ==========================================
# APP ENTRYPOINT & NAVIGATION
# ==========================================
init()

st.sidebar.markdown(f"## 🏥 {NAME}")
st.sidebar.caption("Online Appointment Portal")
st.sidebar.divider()

pages = {
    "Home": home_page,
    "Book Appointment": booking_page,
    "Admin": admin_page,
}
default_nav = st.session_state.get("nav", "Home")
if default_nav not in pages:
    default_nav = "Home"
nav_keys = list(pages.keys())
choice = st.sidebar.radio("Navigation", nav_keys, index=nav_keys.index(default_nav))
st.session_state.nav = choice

st.sidebar.divider()
help_msg = f"Assalam-o-Alaikum, I need help regarding an appointment at {NAME}."
st.sidebar.link_button(
    "💬 WhatsApp Help & Support",
    f"https://wa.me/92{SUPPORT[1:]}?text={quote(help_msg)}",
    type="primary",
    use_container_width=True,
)
st.sidebar.caption(f"📍 {ADDRESS}\n🕒 Mon – Sat: 9 AM to 9 PM")

pages[choice]()
