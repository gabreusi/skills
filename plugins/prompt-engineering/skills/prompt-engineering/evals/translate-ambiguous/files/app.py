from flask import Flask, render_template

from report import sales_summary

app = Flask(__name__)


@app.get("/relatorio")
def relatorio():
    return render_template("relatorio.html", summary=sales_summary())
