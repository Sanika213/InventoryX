
from flask import Flask, jsonify, render_template, request
from database import init_db, mysql

from products import products_bp
from suppliers import suppliers_bp
from purchases import purchases_bp
from sales import sales_bp
from dashboard import dashboard_bp
from stock_movements import stock_movements_bp
from reports import reports_bp

from security_scanner import security_scanner

from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(
    __name__,
    template_folder="../Templates",
    static_folder="../Static"
)

app.config["SECRET_KEY"] = os.getenv(
    "SECRET_KEY",
    "inventoryx_secret_key"
)

# Initialize MySQL
init_db(app)

# Register Blueprints
app.register_blueprint(products_bp)
app.register_blueprint(suppliers_bp)
app.register_blueprint(purchases_bp)
app.register_blueprint(sales_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(stock_movements_bp)
app.register_blueprint(reports_bp)


# PAGE ROUTES

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/products")
def products_page():
    return render_template("products.html")


@app.route("/suppliers")
def suppliers_page():
    return render_template("suppliers.html")


@app.route("/purchases")
def purchases_page():
    return render_template("purchases.html")


@app.route("/sales")
def sales_page():
    return render_template("sales.html")


@app.route("/stock-movements")
def stock_movements_page():
    return render_template("stock_movements.html")


@app.route("/reports")
def reports_page():
    return render_template("reports.html")


@app.route("/security")
def security_page():
    return render_template("security.html")


# DATABASE STATUS API

@app.route("/api/status")
def api_status():
    cursor = None

    try:
        cursor = mysql.connection.cursor()
        cursor.execute("SELECT DATABASE() AS db_name")
        result = cursor.fetchone()

        return jsonify({
            "status": "success",
            "database": result["db_name"],
            "message": "MySQL Connected Successfully"
        })

    except Exception:
        app.logger.exception("Database status check failed")

        return jsonify({
            "status": "error",
            "message": "Database connection failed"
        }), 500

    finally:
        if cursor:
            cursor.close()


# SECURITY SCANNER API

@app.route("/api/security/scan", methods=["POST"])
def scan_security():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "status": "error",
            "message": "Valid JSON object is required"
        }), 400

    if "input" not in data:
        return jsonify({
            "status": "error",
            "message": "Input field is required"
        }), 400

    if not isinstance(data["input"], str):
        return jsonify({
            "status": "error",
            "message": "Input must be a string"
        }), 400

    try:
        result = security_scanner.scan_input(data["input"])

        return jsonify({
            "status": "success",
            "scan_result": result
        }), 200

    except Exception:
        app.logger.exception("Security scan failed")

        return jsonify({
            "status": "error",
            "message": "Security scan could not be completed"
        }), 500


if __name__ == "__main__":
    app.run(debug=True)
