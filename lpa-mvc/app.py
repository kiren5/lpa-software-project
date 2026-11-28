from flask import Flask
from controllers.product_controller import product_bp

app = Flask(__name__)
app.register_blueprint(product_bp)

if __name__ == "__main__":
    app.run(port=5005, debug=True)