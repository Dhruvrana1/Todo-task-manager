from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import os

app = Flask(__name__)

DB_NAME = "tasks.db"


def init_db():
    # Create database table if not exists
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            due_date TEXT,
            priority TEXT,
            is_done INTEGER DEFAULT 0
        )
        """
    )
    conn.commit()
    conn.close()


def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row   # So we can use column names in template
    return conn


@app.route("/")
def index():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM tasks ORDER BY is_done, id DESC")
    tasks = cur.fetchall()
    conn.close()
    return render_template("index.html", tasks=tasks)


@app.route("/add", methods=["POST"])
def add_task():
    title = request.form.get("title")
    description = request.form.get("description")
    due_date = request.form.get("due_date")
    priority = request.form.get("priority")

    if title:  # Only add if title is not empty
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO tasks (title, description, due_date, priority, is_done) VALUES (?,?,?,?,0)",
            (title, description, due_date, priority),
        )
        conn.commit()
        conn.close()

    return redirect(url_for("index"))


@app.route("/toggle/<int:task_id>")
def toggle_task(task_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT is_done FROM tasks WHERE id = ?", (task_id,))
    row = cur.fetchone()

    if row:
        new_status = 0 if row["is_done"] == 1 else 1
        cur.execute("UPDATE tasks SET is_done = ? WHERE id = ?", (new_status, task_id))
        conn.commit()

    conn.close()
    return redirect(url_for("index"))


@app.route("/delete/<int:task_id>")
def delete_task(task_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("index"))


@app.route("/edit/<int:task_id>", methods=["POST"])
def edit_task(task_id):
    title = request.form.get("title")
    description = request.form.get("description")
    due_date = request.form.get("due_date")
    priority = request.form.get("priority")

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        """
        UPDATE tasks
        SET title = ?, description = ?, due_date = ?, priority = ?
        WHERE id = ?
        """,
        (title, description, due_date, priority, task_id),
    )
    conn.commit()
    conn.close()

    return redirect(url_for("index"))


if __name__ == "__main__":
    # Initialize DB when app starts
    if not os.path.exists(DB_NAME):
        init_db()
    else:
        # ensure table exists even if db file exists
        init_db()

    app.run(debug=True)
