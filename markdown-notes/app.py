import sqlite3

from flask import Flask, redirect, render_template, request
from markdown import Markdown

# On the volume in rig.yaml, so a deploy leaves it alone.
DATABASE = "/home/developer/data/notes.db"

app = Flask(__name__)


def query(sql, *values):
    with sqlite3.connect(DATABASE) as db:
        return db.execute(sql, values).fetchall()


query("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, body TEXT)")


def to_html(body):
    converter = Markdown(extensions=["fenced_code"])
    # HTML in a note is shown as text.
    converter.preprocessors.deregister("html_block")
    converter.inlinePatterns.deregister("html")
    return converter.convert(body)


@app.get("/")
def show():
    rows = query("SELECT body FROM notes ORDER BY id DESC")
    return render_template("index.html", notes=[to_html(body) for (body,) in rows])


@app.post("/")
def save():
    query("INSERT INTO notes (body) VALUES (?)", request.form["body"])
    return redirect("/")
