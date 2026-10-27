import mysql.connector
from db_config import DB_CONFIG, DB_NAME

conn = mysql.connector.connect(**DB_CONFIG)
cur = conn.cursor()

cur.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
cur.execute(f"USE {DB_NAME}")

# Drop in this order because SALES depends on the other two tables
cur.execute("DROP TABLE IF EXISTS sales")
cur.execute("DROP TABLE IF EXISTS products")
cur.execute("DROP TABLE IF EXISTS users")

cur.execute("""
CREATE TABLE products (
    product_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL,
    quantity INT NOT NULL,
    price DECIMAL(10,2) NOT NULL
)
""")

cur.execute("""
CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    role VARCHAR(50) NOT NULL,
    email VARCHAR(100) NOT NULL
)
""")

cur.execute("""
CREATE TABLE sales (
    invoice_id VARCHAR(20) PRIMARY KEY,
    product_id INT NOT NULL,
    user_id INT NOT NULL,
    customer_name VARCHAR(100) NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    sale_date DATE NOT NULL,
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id)
)
""")

products = [
    ("Gaming Mouse", "Mice", 15, 79.99),
    ("Mechanical Keyboard", "Keyboards", 8, 149.99),
    ("HD Webcam", "Cameras", 20, 89.99),
    ("USB-C Hub", "Accessories", 25, 59.99),
    ("Monitor Stand", "Accessories", 12, 49.99),
    ("Gaming Headset", "Audio", 10, 119.99),
]
cur.executemany(
    "INSERT INTO products (name, category, quantity, price) VALUES (%s, %s, %s, %s)",
    products,
)

users = [
    ("Alexander Portacio", "System Administrator", "alex@lpa.com.au"),
    ("Store Manager", "Manager", "manager@lpa.com.au"),
    ("Sales Staff", "Staff", "sales@lpa.com.au"),
]
cur.executemany(
    "INSERT INTO users (name, role, email) VALUES (%s, %s, %s)",
    users,
)

sales = [
    ("INV-001", 1, 3, "John Smith", 79.99, "2026-08-01"),
    ("INV-002", 2, 3, "Sarah Lee", 149.99, "2026-08-02"),
    ("INV-003", 3, 3, "Mike Chen", 89.99, "2026-08-03"),
    ("INV-004", 4, 3, "Emma Wilson", 59.99, "2026-08-04"),
]
cur.executemany(
    "INSERT INTO sales (invoice_id, product_id, user_id, customer_name, amount, sale_date) VALUES (%s, %s, %s, %s, %s, %s)",
    sales,
)

conn.commit()
print("Database lpa_db created and loaded.")
cur.execute("SELECT COUNT(*) FROM products")
print("Products:", cur.fetchone()[0])
cur.execute("SELECT COUNT(*) FROM users")
print("Users:", cur.fetchone()[0])
cur.execute("SELECT COUNT(*) FROM sales")
print("Sales:", cur.fetchone()[0])

cur.close()
conn.close()