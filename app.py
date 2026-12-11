import sqlite3
from datetime import date
import calendar
from flask import Flask, render_template, request, redirect, url_for, jsonify

app = Flask(__name__)
DB_NAME = "database.db"

# --- DATABASE HELPER ---
def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cur = conn.cursor()

    # Tasks table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            priority TEXT DEFAULT 'medium',
            due_date TEXT,
            status TEXT DEFAULT 'pending'
        )
    """)

    # Schedule events table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS schedule_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            event_date TEXT NOT NULL,
            event_time TEXT,
            notes TEXT
        )
    """)
    schedule_columns = {
        row["name"] for row in cur.execute("PRAGMA table_info(schedule_events)").fetchall()
    }
    if "notes" not in schedule_columns:
        cur.execute("ALTER TABLE schedule_events ADD COLUMN notes TEXT")

    # Notes table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    # Work logs table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS work_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL,
            log_date TEXT NOT NULL
        )
    """)

    # Habits table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS habits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            created_at TEXT
        )
    """)

    # Habit daily checks table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS habit_checks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            habit_id INTEGER NOT NULL,
            check_date TEXT NOT NULL,
            FOREIGN KEY (habit_id) REFERENCES habits (id)
        )
    """)

    # Health logs table (Sleep & Screen Time)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS health_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            log_date TEXT UNIQUE NOT NULL,
            sleep_hours REAL DEFAULT 0,
            screen_time REAL DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()

# Initialize DB tables on startup
init_db()


# --- DASHBOARD ROUTE ---
@app.route("/")
def dashboard():
    conn = get_db()
    today_dt = date.today()
    today = today_dt.isoformat()
    
    # Generate days for current month
    year, month = today_dt.year, today_dt.month
    num_days = calendar.monthrange(year, month)[1]
    days_in_month = [f"{year}-{month:02d}-{d:02d}" for d in range(1, num_days + 1)]

    # Fetch Habits & Checks
    habits = conn.execute("SELECT * FROM habits").fetchall()
    checks_raw = conn.execute("SELECT habit_id, check_date FROM habit_checks").fetchall()
    checked_set = set((c["habit_id"], c["check_date"]) for c in checks_raw)

    # Fetch Health Logs (Last 7 days)
    health_logs = conn.execute(
        "SELECT * FROM health_logs ORDER BY log_date DESC LIMIT 7"
    ).fetchall()

    tasks = conn.execute("SELECT * FROM tasks WHERE status='pending' ORDER BY due_date ASC").fetchall()
    todays_events = conn.execute("SELECT * FROM schedule_events WHERE event_date=? ORDER BY event_time ASC", (today,)).fetchall()
    recent_notes = conn.execute("SELECT * FROM notes ORDER BY id DESC LIMIT 5").fetchall()

    conn.close()

    return render_template(
        "index.html",
        tasks=tasks,
        events=todays_events,
        notes=recent_notes,
        today=today,
        days_in_month=days_in_month,
        habits=habits,
        checked_set=checked_set,
        health_logs=health_logs
    )


# --- TASKS ROUTES ---
@app.route("/tasks")
def tasks_page():
    conn = get_db()
    tasks = conn.execute("SELECT * FROM tasks ORDER BY status DESC, due_date ASC").fetchall()
    conn.close()
    return render_template("tasks.html", tasks=tasks)

@app.route("/tasks/add", methods=["POST"])
def add_task():
    title = request.form.get("title")
    priority = request.form.get("priority", "medium")
    due_date = request.form.get("due_date")
    if title:
        conn = get_db()
        conn.execute("INSERT INTO tasks (title, priority, due_date) VALUES (?, ?, ?)", (title, priority, due_date))
        conn.commit()
        conn.close()
    return redirect(url_for("tasks_page"))

@app.route("/tasks/complete/<int:task_id>")
def complete_task(task_id):
    conn = get_db()
    conn.execute("UPDATE tasks SET status='done' WHERE id=?", (task_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("tasks_page"))

@app.route("/tasks/delete/<int:task_id>")
def delete_task(task_id):
    conn = get_db()
    conn.execute("DELETE FROM tasks WHERE id=?", (task_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("tasks_page"))


# --- SCHEDULE ROUTES ---
@app.route("/schedule")
def schedule_page():
    conn = get_db()
    events = conn.execute("SELECT * FROM schedule_events ORDER BY event_date ASC, event_time ASC").fetchall()
    conn.close()
    return render_template("schedule.html", events=events)

@app.route("/schedule/add", methods=["POST"])
def add_schedule():
    title = request.form.get("title")
    event_date = request.form.get("event_date")
    event_time = request.form.get("event_time")
    notes = request.form.get("notes", "").strip() or None
    if title and event_date:
        conn = get_db()
        conn.execute(
            "INSERT INTO schedule_events (title, event_date, event_time, notes) VALUES (?, ?, ?, ?)",
            (title, event_date, event_time, notes),
        )
        conn.commit()
        conn.close()
    return redirect(url_for("schedule_page"))

@app.route("/schedule/delete/<int:event_id>")
def delete_schedule(event_id):
    conn = get_db()
    conn.execute("DELETE FROM schedule_events WHERE id=?", (event_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("schedule_page"))


# --- NOTES ROUTES ---
@app.route("/notes")
def notes_page():
    conn = get_db()
    notes = conn.execute("SELECT * FROM notes ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("notes.html", notes=notes)

@app.route("/notes/add", methods=["POST"])
def add_note():
    content = request.form.get("content")
    if content:
        conn = get_db()
        conn.execute("INSERT INTO notes (content, created_at) VALUES (?, ?)", (content, date.today().isoformat()))
        conn.commit()
        conn.close()
    return redirect(url_for("notes_page"))

@app.route("/notes/delete/<int:note_id>")
def delete_note(note_id):
    conn = get_db()
    conn.execute("DELETE FROM notes WHERE id=?", (note_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("notes_page"))


# --- WORK LOG ROUTES ---
@app.route("/log")
def log_page():
    conn = get_db()
    logs = conn.execute("SELECT * FROM work_logs ORDER BY log_date DESC").fetchall()
    conn.close()
    return render_template("log.html", logs=logs)

@app.route("/log/add", methods=["POST"])
def add_log():
    content = request.form.get("content")
    if content:
        conn = get_db()
        conn.execute("INSERT INTO work_logs (content, log_date) VALUES (?, ?)", (content, date.today().isoformat()))
        conn.commit()
        conn.close()
    return redirect(url_for("log_page"))


# --- HABIT & HEALTH TRACKER ROUTES ---
@app.route("/habits/add", methods=["POST"])
def add_habit():
    title = request.form.get("title", "").strip()
    if title:
        conn = get_db()
        conn.execute("INSERT INTO habits (title, created_at) VALUES (?, ?)", (title, date.today().isoformat()))
        conn.commit()
        conn.close()
    return redirect(url_for("dashboard"))

@app.route("/habits/toggle", methods=["POST"])
def toggle_habit():
    data = request.json or {}
    habit_id = data.get("habit_id")
    check_date = data.get("check_date")

    if habit_id and check_date:
        conn = get_db()
        existing = conn.execute(
            "SELECT id FROM habit_checks WHERE habit_id=? AND check_date=?", (habit_id, check_date)
        ).fetchone()

        if existing:
            conn.execute("DELETE FROM habit_checks WHERE id=?", (existing["id"],))
            status = "unchecked"
        else:
            conn.execute("INSERT INTO habit_checks (habit_id, check_date) VALUES (?, ?)", (habit_id, check_date))
            status = "checked"

        conn.commit()
        conn.close()
        return jsonify({"status": status})
    return jsonify({"status": "error"}), 400

@app.route("/health/log", methods=["POST"])
def log_health():
    sleep = request.form.get("sleep_hours", 0)
    screen = request.form.get("screen_time", 0)
    today = date.today().isoformat()

    conn = get_db()
    conn.execute("""
        INSERT INTO health_logs (log_date, sleep_hours, screen_time)
        VALUES (?, ?, ?)
        ON CONFLICT(log_date) DO UPDATE SET sleep_hours=?, screen_time=?
    """, (today, sleep, screen, sleep, screen))
    conn.commit()
    conn.close()
    return redirect(url_for("dashboard"))


# --- CHATBOT ROUTE ---
@app.route("/chatbot", methods=["POST"])
def chatbot():
    data = request.json or {}
    msg = data.get("message", "").lower()
    
    if "task" in msg:
        reply = "You can view and add your tasks from the Tasks tab!"
    elif "habit" in msg or "tracker" in msg:
        reply = "Track your daily habits on the Dashboard tracker grid!"
    elif "sleep" in msg or "screen" in msg:
        reply = "You can log your daily sleep and screen time directly on the Dashboard!"
    else:
        reply = "I'm Nyra! I can help you stay on top of your daily goals, schedule, and notes."
        
    return jsonify({"reply": reply})


if __name__ == "__main__":
    app.run(debug=True)