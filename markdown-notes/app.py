import sqlite3

from flask import Flask, redirect, render_template_string, request
from markdown import markdown

# On the volume in rig.yaml, so a deploy leaves it alone.
DATABASE = "/home/developer/data/notes.db"

PAGE = """
<!doctype html>
<title>Markdown notes</title>
<h1>Markdown notes</h1>
<form method="post">
  <textarea name="body" rows="6" cols="60" placeholder="# Hello" required></textarea><br>
  <button>Save</button>
</form>
{% for note in notes %}<hr>{{ note | safe }}{% endfor %}
"""

app = Flask(__name__)


def query(sql, *values):
    with sqlite3.connect(DATABASE) as db:
        return db.execute(sql, values).fetchall()


query("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, body TEXT)")


@app.get("/")
def show():
    rows = query("SELECT body FROM notes ORDER BY id DESC")
    return render_template_string(PAGE, notes=[markdown(body) for (body,) in rows])


@app.post("/")
def save():
    query("INSERT INTO notes (body) VALUES (?)", request.form["body"])
    return redirect("/")
