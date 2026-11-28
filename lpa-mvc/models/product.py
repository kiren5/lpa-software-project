# MODEL: holds the product data and the rules for changing it.
# Sample data only (no real customer data).

products = [
    {"id": 1, "name": "Wireless Mouse", "price": 29.95, "stock": 40},
    {"id": 2, "name": "Mechanical Keyboard", "price": 89.00, "stock": 15},
    {"id": 3, "name": "USB-C Hub", "price": 45.50, "stock": 25},
]


def get_all():
    return products


def get_by_id(product_id):
    for p in products:
        if p["id"] == product_id:
            return p
    return None


def add(name, price, stock):
    new_id = max([p["id"] for p in products], default=0) + 1
    product = {"id": new_id, "name": name, "price": price, "stock": stock}
    products.append(product)
    return product


def update(product_id, name, price, stock):
    product = get_by_id(product_id)
    if product is None:
        return None
    product["name"] = name
    product["price"] = price
    product["stock"] = stock
    return product


def delete(product_id):
    product = get_by_id(product_id)
    if product is None:
        return False
    products.remove(product)
    return True