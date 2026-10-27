from flask import Flask, render_template, request, redirect, url_for, abort
import mysql.connector
from db_config import DB_CONFIG, DB_NAME

app = Flask(__name__)

CATEGORIES = ["Mice", "Keyboards", "Cameras", "Audio", "Accessories"]


def get_db():
    return mysql.connector.connect(database=DB_NAME, **DB_CONFIG)


def query(sql, params=(), one=False):
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute(sql, params)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    if one:
        return rows[0] if rows else None
    return rows


def execute(sql, params=()):
    conn = get_db()
    cur = conn.cursor()
    cur.execute(sql, params)
    conn.commit()
    cur.close()
    conn.close()


def validate_numbers(form):
    """Check quantity and price. Returns (quantity, price, error_message)."""
    try:
        quantity = int(form.get("quantity", ""))
        price = float(form.get("price", ""))
    except ValueError:
        return None, None, "Quantity must be a whole number and price must be a number."
    if quantity < 0:
        return None, None, "Quantity cannot be negative."
    if price <= 0 or price > 100000:
        return None, None, "Price must be greater than 0 and no more than 100000."
    return quantity, price, None


@app.route("/")
def dashboard():
    stock = query("SELECT COUNT(*) AS c, COALESCE(SUM(quantity * price), 0) AS v FROM products", one=True)
    sales = query("SELECT COUNT(*) AS c, COALESCE(SUM(amount), 0) AS t FROM sales", one=True)
    users = query("SELECT COUNT(*) AS c FROM users", one=True)
    return render_template(
        "dashboard.html",
        stock_count=stock["c"],
        total_stock_value=stock["v"],
        sales_count=sales["c"],
        total_sales=sales["t"],
        user_count=users["c"],
    )


@app.route("/stock")
def stock():
    items = query("SELECT product_id AS id, name, category, quantity, price FROM products ORDER BY product_id")
    return render_template("stock.html", stock=items)


@app.route("/stock/edit/<int:item_id>", methods=["GET", "POST"])
def edit_stock(item_id):
    item = query(
        "SELECT product_id AS id, name, category, quantity, price FROM products WHERE product_id = %s",
        (item_id,),
        one=True,
    )
    if item is None:
        abort(404)
    if request.method == "POST":
        quantity, price, error = validate_numbers(request.form)
        if error:
            return render_template("edit_stock.html", item=item, error=error)
        execute(
            "UPDATE products SET quantity = %s, price = %s WHERE product_id = %s",
            (quantity, price, item_id),
        )
        return redirect(url_for("stock"))
    return render_template("edit_stock.html", item=item)


@app.route("/stock/add", methods=["GET", "POST"])
def add_stock():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category = request.form.get("category", "")
        if not name or len(name) > 100:
            error = "Product name is required (maximum 100 characters)."
        elif category not in CATEGORIES:
            error = "Please choose a valid category."
        else:
            quantity, price, error = validate_numbers(request.form)
        if error:
            return render_template("add_stock.html", error=error)
        execute(
            "INSERT INTO products (name, category, quantity, price) VALUES (%s, %s, %s, %s)",
            (name, category, quantity, price),
        )
        return redirect(url_for("stock"))
    return render_template("add_stock.html")


@app.route("/stock/delete/<int:item_id>", methods=["POST"])
def delete_stock(item_id):
    try:
        execute("DELETE FROM products WHERE product_id = %s", (item_id,))
    except mysql.connector.Error:
        pass  # product has sales records, so MySQL refuses to delete it
    return redirect(url_for("stock"))


@app.route("/sales")
def sales():
    rows = query(
        "SELECT s.invoice_id, s.customer_name AS customer, p.name AS item, "
        "s.amount, s.sale_date AS date "
        "FROM sales s JOIN products p ON s.product_id = p.product_id "
        "ORDER BY s.sale_date"
    )
    return render_template("sales.html", sales=rows)


@app.route("/admin")
def admin():
    rows = query("SELECT user_id AS id, name, role, email FROM users")
    return render_template("admin.html", users=rows)


if __name__ == "__main__":
    app.run(debug=True, port=5003)