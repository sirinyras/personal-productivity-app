# MyDay — Personal Productivity App

A Flask + SQLite web app with a **Schedule**, **To-Do List**, **Notepad**,
**Daily Work Log**, and a **rule-based chatbot** that can read/write all of them.

This README is your step-by-step roadmap, written for a first-time project builder.

---

## 0. What you're getting

```
personal-productivity-app/
├── app.py              # Flask app: all routes (pages) live here
├── chatbot.py           # Rule-based chatbot logic
├── requirements.txt     # Python packages needed
├── templates/           # HTML pages (Jinja2 templates)
│   ├── base.html         # shared layout + navbar + chatbot widget
│   ├── index.html        # dashboard
│   ├── tasks.html
│   ├── schedule.html
│   ├── notes.html
│   └── log.html
└── static/
    ├── style.css
    └── script.js         # chatbot widget behavior
```

Data is stored in a local file `productivity.db` (SQLite) — created automatically
the first time you run the app. No external database setup needed.

---

## 1. Install Python (if you haven't)

Check if you already have it:
```bash
python3 --version
```
If not installed, download from https://www.python.org/downloads/ (3.9+).

---

## 2. Set up a virtual environment (best practice)

From inside the `personal-productivity-app` folder:

```bash
python3 -m venv venv

# Activate it:
# Mac/Linux:
source venv/bin/activate
# Windows:
venv\Scripts\activate
```

You'll see `(venv)` appear in your terminal — that means it's active.

---

## 3. Install dependencies

```bash
pip install -r requirements.txt
```

This installs Flask (the only real dependency).

---

## 4. Run the app

```bash
python app.py
```

You should see something like:
```
 * Running on http://127.0.0.1:5000
```

Open that link in your browser. You'll see the Dashboard.

---

## 5. How to use it

- **Dashboard** — today's schedule, pending tasks, recent notes at a glance
- **Tasks** — add a task with priority + due date, mark done, delete
- **Schedule** — add events with date/time
- **Notes** — freeform sticky-note style notepad
- **Work Log** — journal what you did each day
- **Chatbot (bottom-right 💬 button)** — type commands like:
  - `show tasks`
  - `schedule today`
  - `add task: submit assignment`
  - `note: remember to call mom`
  - `log: finished DBMS lab`
  - `done submit assignment`
  - `help`

---

## 6. How the code fits together (for understanding, not just copying)

- **`app.py`** defines *routes* — a route is a URL + a Python function that runs
  when someone visits it. E.g. `@app.route("/tasks")` runs `tasks_page()` and
  renders `tasks.html`.
- **SQLite** is a file-based database — no server to install. `get_db()` opens
  a connection, `init_db()` creates the tables the first time.
- **Templates** use Jinja2 (`{{ variable }}`, `{% for %}` loops) to turn your
  Python data into HTML.
- **`chatbot.py`** is pure Python — it uses `re` (regex) to detect patterns like
  `"add task: ..."` and then runs the same kind of SQL as the rest of the app.
- **`script.js`** just sends your chatbot message to `/chatbot` via `fetch()`
  and shows the reply — no page reload.

---

## 7. Project Roadmap (build it in phases — great for showing progress)

### Phase 1 — MVP (you have this now)
- [x] Tasks, Schedule, Notes, Work Log — full CRUD (create/read/update/delete)
- [x] Dashboard summary view
- [x] Rule-based chatbot for quick actions

### Phase 2 — Polish & realism
- [ ] Add user login (Flask-Login) so it's multi-user
- [ ] Add task categories/tags (college, personal, project-work)
- [ ] Add a weekly calendar view for the schedule (not just a table)
- [ ] Add search/filter on tasks and notes
- [ ] Deploy it live (Render.com or PythonAnywhere — both have free tiers)

### Phase 3 — Make the chatbot "AI-powered" (great resume line)
Right now the chatbot is rule-based (regex). To make it a real NLP/LLM chatbot:
- Replace `handle_message()` in `chatbot.py` with a call to an LLM API
  (e.g. Anthropic's API) — send it the user's message + their current
  tasks/schedule as context, and ask it to reply naturally or return a
  structured action (like `{"action": "add_task", "title": "..."}`) that
  your Flask code then executes.
- This turns your project into a genuine "LLM + tool use" project —
  a strong portfolio piece.

### Phase 4 — Stretch goals
- [ ] Reminders/notifications (email or browser push)
- [ ] Export tasks/notes to PDF or CSV
- [ ] Mobile-friendly PWA version
- [ ] Analytics: "You completed 80% of tasks this week"

---

## 8. Suggested Git workflow (for your resume/GitHub)

```bash
git init
git add .
git commit -m "Initial MVP: tasks, schedule, notes, work log, chatbot"
```
Push to GitHub, write a good README (this one works!), and add screenshots.
This is the kind of project recruiters like: full-stack, uses a real database,
solves a genuine personal problem, and has a clear growth path (the phases above).
