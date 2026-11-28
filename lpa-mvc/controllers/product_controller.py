# CONTROLLER: receives each request, asks the Model for data, picks the View.
from flask import Blueprint, render_template, request, redirect, url_for, jsonify
from models import product as product_model

product_bp = Blueprint("products", __name__)


def read_fields(data):
    """Check the incoming data. Returns (name, price, stock) or None if invalid."""
    name = (data.get("name") or "").strip()
    try:
        price = float(data.get("price"))
        stock = int(data.get("stock"))
    except (TypeError, ValueError):
        return None
    if not name or price < 0 or stock < 0:
        return None
    return name, price, stock


@product_bp.route("/")
def home():
    # HTTP redirect: sends the browser on to /products
    return redirect(url_for("products.list_products"))


@product_bp.route("/products", methods=["GET"])
def list_products():
    # GET: build the model data and return the dynamic view
    return render_template("products.html", products=product_model.get_all())


@product_bp.route("/products", methods=["POST"])
def create_product():
    data = request.get_json(silent=True) or request.form
    fields = read_fields(data)
    if fields is None:
        return jsonify(error="Invalid product data"), 400
    product = product_model.add(*fields)
    if request.is_json:
        return jsonify(product), 201
    return redirect(url_for("products.list_products"))


@product_bp.route("/products/<int:product_id>", methods=["PUT"])
def update_product(product_id):
    data = request.get_json(silent=True) or {}
    fields = read_fields(data)
    if fields is None:
        return jsonify(error="Invalid product data"), 400
    product = product_model.update(product_id, *fields)
    if product is None:
        return jsonify(error="Product not found"), 404
    return jsonify(product), 200


@product_bp.route("/products/<int:product_id>", methods=["DELETE"])
def delete_product(product_id):
    if not product_model.delete(product_id):
        return jsonify(error="Product not found"), 404
    return jsonify(message="Product deleted"), 200