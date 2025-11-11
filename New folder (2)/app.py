from flask import Flask, render_template, request, redirect, session, url_for
import sqlite3

from sqlalchemy import SQLAlchemy 
app = Flask(__name__)
app.secret_key = "secret_key_change_krna"

# --- Database Init ---
def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        task TEXT,
        status TEXT DEFAULT 'Active'
    )""")
    conn.commit()
    conn.close()

init_db()

# --- Register ---
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        c = conn.cursor()

        try:
            c.execute("INSERT INTO users(username, password) VALUES(?,?)", (username, password))
            conn.commit()
            return redirect("/login")
        except:
            return "User already exists!"
    return render_template("register.html")

# --- Login ---
@app.route("/", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()

        if user:
            session["user_id"] = user[0]
            return redirect("/dashboard")
        else:
            return "Invalid Credentials"
    return render_template("login.html")

# --- Dashboard & Tasks list ---
@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "user_id" not in session:
        return redirect("/login")

    user_id = session["user_id"]

    if request.method == "POST":
        task = request.form["task"]
        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("INSERT INTO tasks(user_id, task) VALUES(?,?)", (user_id, task))
        conn.commit()

    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("SELECT * FROM tasks WHERE user_id=?", (user_id,))
    tasks = c.fetchall()
    return render_template("dashboard.html", tasks=tasks)

# --- Edit Task ---
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    if request.method == "POST":
        updated_task = request.form["task"]
        c.execute("UPDATE tasks SET task=? WHERE id=?", (updated_task, id))
        conn.commit()
        return redirect("/dashboard")

    c.execute("SELECT * FROM tasks WHERE id=?", (id,))
    task = c.fetchone()
    return render_template("edit_task.html", task=task)

# --- Change Status (Active/Inactive) ---
@app.route("/toggle/<int:id>")
def toggle(id):
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("SELECT status FROM tasks WHERE id=?", (id,))
    status = c.fetchone()[0]

    new_status = "Inactive" if status == "Active" else "Active"
    c.execute("UPDATE tasks SET status=? WHERE id=?", (new_status, id))
    conn.commit()
    return redirect("/dashboard")



# --- Delete Task ---
@app.route("/delete/<int:id>")
def delete(id):
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("DELETE FROM tasks WHERE id=?", (id,))
    conn.commit()
    return redirect("/dashboard")





# --- Logout ---
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

app.run(debug=True)
