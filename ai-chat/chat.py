import os

from flask import Flask, render_template_string, request
from openai import OpenAI, OpenAIError

MODEL = os.environ["MODEL"]

PAGE = """
<!doctype html>
<title>AI chat</title>
<h1>AI chat</h1>
<p>Model: {{ model }}</p>
<form method="post">
  <input name="message" size="60" placeholder="Ask something" required autofocus>
  <button>Send</button>
</form>
{% if message %}<p><b>You:</b> {{ message }}</p><p style="white-space: pre-wrap">{{ reply }}</p>{% endif %}
"""

app = Flask(__name__)
# Reads OPENAI_BASE_URL and OPENAI_API_KEY, which ai.managed gives the app. The
# key is a placeholder: Rigbox adds the real one on the way out.
client = OpenAI()


def ask(message):
    try:
        answer = client.chat.completions.create(model=MODEL, messages=[{"role": "user", "content": message}])
        return answer.choices[0].message.content
    except OpenAIError as error:
        return f"No answer: {error}"


@app.route("/", methods=["GET", "POST"])
def chat():
    message = request.form.get("message")
    return render_template_string(PAGE, model=MODEL, message=message, reply=message and ask(message))
