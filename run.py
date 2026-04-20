import streamlit as st
import pandas as pd
from datetime import datetime, date
import sqlite3

HOSPITAL_NAME = "MetroCare Multispeciality Hospital"
HOSPITAL_SHORT = "MetroCare"
TAGLINE = "Compassionate care · Clinical excellence · Your health, our priority"
ACCENT = "#1d4ed8"

def _inject_ui_styles():
    st.markdown(f"""<style></style>""", unsafe_allow_html=True)

def _top_navbar():
    st.markdown(f"""<div>☰ {HOSPITAL_SHORT}</div>""", unsafe_allow_html=True)

def _hospital_hero():
    st.markdown(f"""<h1>{HOSPITAL_NAME}</h1><p>{TAGLINE}</p>""", unsafe_allow_html=True)

def _sidebar_brand():
    st.markdown(f"""**{HOSPITAL_SHORT}**""")

def _sidebar_shortcuts():
    st.markdown("""Shortcuts: Tab navigation""")

def _section_title(text: str):
    st.markdown(f"### {text}")

st.set_page_config(page_title=f"{HOSPITAL_SHORT}", layout="wide")

_inject_ui_styles()

conn = sqlite3.connect("hospital.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS appointments (
id INTEGER PRIMARY KEY AUTOINCREMENT,
user TEXT,
doctor TEXT,
date TEXT,
time TEXT,
status TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
email TEXT PRIMARY KEY,
password TEXT NOT NULL,
role TEXT NOT NULL
)
""")

conn.commit()

if "db_reset" not in st.session_state:
    cursor.execute("DELETE FROM appointments")
    cursor.execute("DELETE FROM users")
    conn.commit()
    st.session_state.db_reset = True
    st.session_state.logged_in = False
    st.session_state.user = ""
    st.session_state.guest_view = "Login"
    st.session_state.queue = []

cursor.execute("""
SELECT user, doctor, date, time, status FROM appointments
WHERE status = 'Booked' ORDER BY doctor, date, time
""")

st.session_state.queue = [
    {"user": r[0], "doctor": r[1], "date": r[2], "time": r[3], "status": r[4]}
    for r in cursor.fetchall()
]

def get_role_from_email(email):
    email = email.strip().lower()
    if any(d in email for d in ["@gmail.com", "@yahoo.com", "@hotmail.com"]):
        return "patient"
    elif "@xyz.ac.in" in email:
        return "admin" if email.startswith("admin") else "doctor"
    return "unknown"

DOCTORS = ["dr_smith@xyz.ac.in", "dr_john@xyz.ac.in", "dr_meera@xyz.ac.in"]

def generate_slots():
    return ["09:00", "09:30", "10:00", "10:30"]

def is_slot_available(doctor, d, t):
    cursor.execute("""
    SELECT COUNT(*) FROM appointments
    WHERE doctor=? AND date=? AND time=? AND status='Booked'
    """, (doctor, d, t))
    return cursor.fetchone()[0] < 1

def is_patient_busy(user, d, t):
    cursor.execute("""
    SELECT COUNT(*) FROM appointments
    WHERE user=? AND date=? AND time=? AND status='Booked'
    """, (user, d, t))
    return cursor.fetchone()[0] > 0

def update_queue():
    cursor.execute("""
    SELECT user, doctor, date, time, status FROM appointments
    WHERE status = 'Booked' ORDER BY doctor, date, time
    """)
    st.session_state.queue = [
        {"user": r[0], "doctor": r[1], "date": r[2], "time": r[3], "status": r[4]}
        for r in cursor.fetchall()
    ]

def login():
    _section_title("Login")
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")
    if st.button("Login"):
        cursor.execute("SELECT password FROM users WHERE email=?", (email,))
        row = cursor.fetchone()
        if row and row[0] == password:
            st.session_state.logged_in = True
            st.session_state.user = email
            st.rerun()
        else:
            st.error("Invalid login")

def register():
    _section_title("Register")
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")
    if st.button("Register"):
        role = get_role_from_email(email)
        if role == "unknown":
            st.error("Invalid email")
            return
        cursor.execute("INSERT OR REPLACE INTO users VALUES (?, ?, ?)", (email, password, role))
        conn.commit()
        st.success("Registered")

def book_appointment():
    _section_title("Book Appointment")
    doctor = st.selectbox("Doctor", DOCTORS)
    d = str(st.date_input("Date", min_value=date.today()))
    slots = generate_slots()
    available = [s for s in slots if is_slot_available(doctor, d, s)]
    t = st.selectbox("Time", available)
    if st.button("Book"):
        cursor.execute("INSERT INTO appointments VALUES (NULL, ?, ?, ?, ?, 'Booked')",
                       (st.session_state.user, doctor, d, t))
        conn.commit()
        st.success("Booked")

def show_queue():
    _section_title("Queue")
    update_queue()
    df = pd.DataFrame(st.session_state.queue)
    st.dataframe(df)

def doctor_dashboard():
    _section_title("Doctor Dashboard")
    update_queue()
    df = pd.DataFrame([q for q in st.session_state.queue if q["doctor"] == st.session_state.user])
    st.dataframe(df)

def admin_panel():
    _section_title("Admin Panel")
    update_queue()
    df = pd.DataFrame(st.session_state.queue)
    st.dataframe(df)

def logout():
    st.session_state.logged_in = False
    st.rerun()

_top_navbar()
_hospital_hero()

if not st.session_state.logged_in:
    with st.sidebar:
        _sidebar_brand()
        choice = st.radio("Menu", ["Login", "Register"])
    if choice == "Login":
        login()
    else:
        register()
else:
    cursor.execute("SELECT role FROM users WHERE email=?", (st.session_state.user,))
    role = cursor.fetchone()[0]

    with st.sidebar:
        if role == "admin":
            menu = st.selectbox("Menu", ["Admin Panel", "Logout"])
        elif role == "doctor":
            menu = st.selectbox("Menu", ["Doctor Dashboard", "Logout"])
        else:
            menu = st.selectbox("Menu", ["Book", "Queue", "Logout"])

    if role == "admin":
        if menu == "Admin Panel":
            admin_panel()
        else:
            logout()
    elif role == "doctor":
        if menu == "Doctor Dashboard":
            doctor_dashboard()
        else:
            logout()
    else:
        if menu == "Book":
            book_appointment()
        elif menu == "Queue":
            show_queue()
        else:
            logout()