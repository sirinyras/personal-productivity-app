"""
chatbot.py
----------
A rule-based chatbot for Nyra.
Interacts directly with the SQLite database to fetch, add, and update
tasks, notes, schedule, logs, habits, and daily metrics.
"""

import re
from datetime import date


def handle_message(message, conn):
    text = message.strip().lower()

    # ---- 1. Show today's schedule ----
    if "schedule" in text or ("today" in text and "task" not in text and "habit" not in text):
        today = date.today().isoformat()
        rows = conn.execute(
            "SELECT title, event_time FROM schedule_events WHERE event_date=? ORDER BY event_time",
            (today,)
        ).fetchall()
        if not rows:
            return "You have nothing scheduled for today! 🎉"
        lines = [f"- {r['title']}" + (f" at {r['event_time']}" if r['event_time'] else "") for r in rows]
        return "Here's today's schedule:\n" + "\n".join(lines)

    # ---- 2. Show pending tasks ----
    if re.search(r"(show|what|list).*(task|to-?do)", text) or text in ("tasks", "todo", "to-do"):
        rows = conn.execute("SELECT title, due_date FROM tasks WHERE status='pending' ORDER BY due_date ASC").fetchall()
        if not rows:
            return "No pending tasks. You're all caught up!"
        lines = [f"- {r['title']}" + (f" (due {r['due_date']})" if r['due_date'] else "") for r in rows]
        return "Your pending tasks:\n" + "\n".join(lines)

    # ---- 3. Show habit status ----
    if "habit" in text or "routine" in text:
        today = date.today().isoformat()
        habits = conn.execute("SELECT id, title FROM habits").fetchall()
        if not habits:
            return "You haven't added any daily habits yet."
        
        checks = conn.execute("SELECT habit_id FROM habit_checks WHERE check_date=?", (today,)).fetchall()
        checked_ids = {c["habit_id"] for c in checks}
        
        lines = []
        for h in habits:
            status = "✓ Done" if h["id"] in checked_ids else "☐ Pending"
            lines.append(f"- {h['title']}: {status}")
        return "Today's Habit Tracker Status:\n" + "\n".join(lines)

    # ---- 4. Show sleep/screen metrics ----
    if "sleep" in text or "screen" in text or "metrics" in text:
        today = date.today().isoformat()
        row = conn.execute("SELECT sleep_hours, screen_time FROM health_logs WHERE log_date=?", (today,)).fetchone()
        if not row:
            return "No sleep or screen time metrics logged for today yet."
        return f"Today's Metrics:\n😴 Sleep: {row['sleep_hours']} hrs\n📱 Screen Time: {row['screen_time']} hrs"

    # ---- 5. Add a task: "add task: buy groceries" ----
    match = re.match(r"add task[:\-]?\s*(.+)", text)
    if match:
        title = match.group(1).strip()
        conn.execute(
            "INSERT INTO tasks (title, priority, due_date, status) VALUES (?, 'medium', NULL, 'pending')",
            (title,)
        )
        conn.commit()
        return f"Added task: \"{title}\""

    # ---- 6. Add a note: "note: remember to call mom" ----
    match = re.match(r"(?:add )?note[:\-]?\s*(.+)", text)
    if match:
        content = match.group(1).strip()
        conn.execute(
            "INSERT INTO notes (content, created_at) VALUES (?, ?)",
            (content, date.today().isoformat())
        )
        conn.commit()
        return f"Saved note: \"{content}\""

    # ---- 7. Log today's work: "log: finished assignment" ----
    match = re.match(r"log[:\-]?\s*(.+)", text)
    if match:
        content = match.group(1).strip()
        today = date.today().isoformat()
        conn.execute(
            "INSERT INTO work_logs (log_date, content) VALUES (?, ?)",
            (today, content)
        )
        conn.commit()
        return f"Logged for today: \"{content}\""

    # ---- 8. Complete a task: "done buy groceries" / "complete buy groceries" ----
    match = re.match(r"(?:done|complete[d]?)\s+(.+)", text)
    if match:
        title = match.group(1).strip()
        row = conn.execute(
            "SELECT id FROM tasks WHERE lower(title) LIKE ? AND status='pending'",
            (f"%{title}%",)
        ).fetchone()
        if row:
            conn.execute("UPDATE tasks SET status='done' WHERE id=?", (row["id"],))
            conn.commit()
            return f"Marked as done: \"{title}\""
        return f"Couldn't find a pending task matching \"{title}\"."

    # ---- 9. Greetings ----
    if text in ("hi", "hello", "hey", "hy"):
        return "Hey! I'm Nyra. I can show or update your tasks, schedule, habits, and logs. Try 'show tasks' or 'show habits'."

    # ---- 10. Help ----
    if "help" in text:
        return (
            "Here are things you can ask me:\n"
            "- show tasks\n"
            "- show habits\n"
            "- schedule today\n"
            "- metrics\n"
            "- add task: <text>\n"
            "- note: <text>\n"
            "- log: <text>\n"
            "- done <task name>"
        )

    # ---- Fallback ----
    return "I didn't understand that. Type 'help' to see what commands I accept."