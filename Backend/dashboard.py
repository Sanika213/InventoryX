
from flask import Blueprint, jsonify
from database import mysql

dashboard_bp = Blueprint(
    "dashboard",
    __name__,
    url_prefix="/api/dashboard"
)


@dashboard_bp.route("/summary", methods=["GET"])
def dashboard_summary():

    cursor = None

    try:
        cursor = mysql.connection.cursor()

        cursor.execute("""
            SELECT
                (SELECT COUNT(*) FROM products)
                    AS total_products,

                (SELECT COUNT(*) FROM suppliers)
                    AS total_suppliers,

                (SELECT COUNT(*) FROM purchases)
                    AS total_purchases,

                (SELECT COUNT(*) FROM sales)
                    AS total_sales,

                (SELECT COALESCE(SUM(quantity), 0)
                 FROM products)
                    AS available_stock,

                (SELECT COUNT(*) FROM products
                 WHERE quantity <= minimum_stock)
                    AS low_stock_products,

                (SELECT COALESCE(SUM(total_amount), 0)
                 FROM purchases)
                    AS purchase_amount,

                (SELECT COALESCE(SUM(total_amount), 0)
                 FROM sales)
                    AS sales_amount
        """)

        result = cursor.fetchone()

        low_stock_count = result["low_stock_products"]

        if low_stock_count > 0:
            alert_status = "warning"
            alert_message = (
                f"Attention! {low_stock_count} product(s) "
                "have low stock. Please restock."
            )
        else:
            alert_status = "success"
            alert_message = "All products have sufficient stock."

        return jsonify({
            "status": "success",
            "dashboard": result,
            "low_stock_alert": {
                "count": low_stock_count,
                "status": alert_status,
                "message": alert_message
            }
        })

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

    finally:
        if cursor:
            cursor.close()
