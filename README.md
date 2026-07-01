# Hospital Queue Management System

A Streamlit web app for MetroCare Multispeciality Hospital to manage patient appointment booking and doctor queues.

## Features

- **Patients** — register, log in, book appointments with a doctor for an available date/time slot, and view the live booking queue.
- **Doctors** — log in and view their own appointment queue.
- **Admins** — log in and view the full appointment queue across all doctors.
- Role is derived automatically from the email domain at registration:
  - `@gmail.com`, `@yahoo.com`, `@hotmail.com` → patient
  - `@xyz.ac.in` → doctor, or admin if the email starts with `admin`

## Requirements

- Python 3.9+
- [Streamlit](https://streamlit.io/)
- pandas

Install dependencies:

```bash
pip install streamlit pandas
```

## Running the app

```bash
streamlit run run.py
```

This starts a local server (by default at `http://localhost:8501`) and opens the app in your browser.

## Data storage

Appointment and user data are stored in a local SQLite database, `hospital.db`, created automatically on first run.

> **Note:** The app clears all `appointments` and `users` data at the start of every new session, so registered accounts and bookings do not persist between runs.

## Available doctors

- `dr_smith@xyz.ac.in`
- `dr_john@xyz.ac.in`
- `dr_meera@xyz.ac.in`

Available appointment slots per doctor/day: `09:00`, `09:30`, `10:00`, `10:30`.
