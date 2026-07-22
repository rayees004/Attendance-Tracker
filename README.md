# Attendance Tracker (Django)

A batch-wise student attendance tracking web app built with Django, SQLite,
and HTML/CSS/JS for the interactive attendance-marking screen.

## Features
- Create batches (e.g. "Data Science - Batch 2026 A")
- Add students to a batch (roll number, name, email, phone)
- Mark attendance for an entire batch on a chosen date, with a
  Present/Absent/Late toggle per student (JS-driven, saved via AJAX
  without reloading the page)
- "Mark All Present" / "Mark All Absent" bulk buttons
- Per-batch attendance report with totals and attendance percentage
  (filterable by date range)
- Django admin panel for direct database access

## Requirements
- Python 3.10+
- pip

## Setup

```bash
cd attendance_system
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt

python manage.py migrate
python manage.py createsuperuser   # create your own admin login
python manage.py runserver
```

Then open http://127.0.0.1:8000/ in your browser.
Django admin is at http://127.0.0.1:8000/admin/.

A demo admin account is pre-created in this package:
- username: `admin`
- password: `admin123`
(Change this password before deploying anywhere public.)

## Project structure

```
attendance_system/
  attendance_system/      # Django project settings & urls
  tracker/
    models.py             # Batch, Student, AttendanceRecord
    views.py              # all page logic + save_attendance AJAX endpoint
    forms.py              # BatchForm, StudentForm
    templates/tracker/    # HTML templates (Django template language)
    static/tracker/       # style.css and script.js
  db.sqlite3               # SQLite database (already migrated)
  manage.py
```

## How batch-wise attendance works
1. Create a Batch.
2. Add students to that batch.
3. Open the batch and click "Mark Attendance". Pick a date, tap
   Present/Absent/Late for each student, then "Save Attendance" — this
   sends the data as JSON to `/batch/<id>/attendance/save/` which
   Django saves into the `AttendanceRecord` table (one row per student
   per date, upserted if you re-save the same date).
4. Use "Report" on a batch to see totals and attendance % per student,
   optionally filtered by date range.

## Notes for production
- Change `SECRET_KEY` in `attendance_system/settings.py`.
- Set `DEBUG = False` and set `ALLOWED_HOSTS` to your real domain.
- SQLite is fine for small deployments; swap `DATABASES` in
  `settings.py` for PostgreSQL/MySQL for larger scale.
