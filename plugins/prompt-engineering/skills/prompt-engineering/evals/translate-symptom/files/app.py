from flask import Flask, jsonify, render_template

from orders import get_conn, list_orders

app = Flask(__name__)


@app.get("/orders")
def orders_json():
    return jsonify(list_orders(get_conn()))


@app.get("/pedidos")
def orders_page():
    return render_template("pedidos.html", orders=list_orders(get_conn()))
