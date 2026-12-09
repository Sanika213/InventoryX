
from flask import Blueprint, jsonify, request
from database import mysql

reports_bp = Blueprint(
    "reports",
    __name__,
    url_prefix="/api/reports"
)


def date_filter(column):
    conditions = []
    values = []

    start_date = request.args.get("start_date")
    end_date = request.args.get("end_date")

    if start_date:
        conditions.append(f"DATE({column}) >= %s")
        values.append(start_date)

    if end_date:
        conditions.append(f"DATE({column}) <= %s")
        values.append(end_date)

    where = ""
    if conditions:
        where = " WHERE " + " AND ".join(conditions)

    return where, values


# ---------------- SALES REPORT ----------------

@reports_bp.route("/sales", methods=["GET"])
def sales_report():
    cursor = None

    try:
        cursor = mysql.connection.cursor()
        where, values = date_filter("s.sale_date")

        cursor.execute(f"""
            SELECT
                s.id,
                s.product_id,
                p.product_name,
                s.quantity,
                s.total_amount,
                s.sale_date
            FROM sales s
            JOIN products p ON s.product_id = p.id
            {where}
            ORDER BY s.id DESC
        """, tuple(values))

        sales = cursor.fetchall()

        cursor.execute(f"""
            SELECT
                COUNT(*) AS total_transactions,
                COALESCE(SUM(s.quantity), 0) AS total_quantity,
                COALESCE(SUM(s.total_amount), 0) AS total_revenue
            FROM sales s
            {where}
        """, tuple(values))

        summary = cursor.fetchone()

        return jsonify({
            "status": "success",
            "summary": summary,
            "sales": sales
        })

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

    finally:
        if cursor:
            cursor.close()


# ---------------- PURCHASE REPORT ----------------

@reports_bp.route("/purchases", methods=["GET"])
def purchase_report():
    cursor = None

    try:
        cursor = mysql.connection.cursor()
        where, values = date_filter("p.purchase_date")

        cursor.execute(f"""
            SELECT
                p.id,
                p.product_id,
                pr.product_name,
                p.supplier_id,
                s.supplier_name,
                p.quantity,
                p.total_amount,
                p.purchase_date,
                p.expiry_date
            FROM purchases p
            JOIN products pr ON p.product_id = pr.id
            JOIN suppliers s ON p.supplier_id = s.id
            {where}
            ORDER BY p.id DESC
        """, tuple(values))

        purchases = cursor.fetchall()

        cursor.execute(f"""
            SELECT
                COUNT(*) AS total_transactions,
                COALESCE(SUM(p.quantity), 0) AS total_quantity,
                COALESCE(SUM(p.total_amount), 0) AS total_expenses
            FROM purchases p
            {where}
        """, tuple(values))

        summary = cursor.fetchone()

        return jsonify({
            "status": "success",
            "summary": summary,
            "purchases": purchases
        })

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

    finally:
        if cursor:
            cursor.close()


# ---------------- STOCK REPORT ----------------

@reports_bp.route("/stock", methods=["GET"])
def stock_report():
    cursor = None

    try:
        cursor = mysql.connection.cursor()

        cursor.execute("""
            SELECT
                id,
                product_name,
                sku,
                category,
                purchase_price,
                selling_price,
                quantity,
                minimum_stock,
                CASE
                    WHEN quantity <= 0 THEN 'OUT OF STOCK'
                    WHEN quantity <= minimum_stock THEN 'LOW STOCK'
                    ELSE 'IN STOCK'
                END AS stock_status
            FROM products
            ORDER BY product_name
        """)

        products = cursor.fetchall()

        cursor.execute("""
            SELECT
                COUNT(*) AS total_products,
                COALESCE(SUM(quantity), 0) AS total_stock,
                COALESCE(
                    SUM(quantity * purchase_price), 0
                ) AS stock_value,
                COALESCE(
                    SUM(
                        CASE
                            WHEN quantity <= minimum_stock
                            THEN 1 ELSE 0
                        END
                    ), 0
                ) AS low_stock_products
            FROM products
        """)

        summary = cursor.fetchone()

        return jsonify({
            "status": "success",
            "summary": summary,
            "products": products
        })

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

    finally:
        if cursor:
            cursor.close()


# ---------------- PROFIT & LOSS REPORT ----------------

@reports_bp.route("/profit-loss", methods=["GET"])
def profit_loss_report():
    cursor = None

    try:
        cursor = mysql.connection.cursor()
        where, values = date_filter("s.sale_date")

        cursor.execute(f"""
            SELECT
                COALESCE(SUM(s.total_amount), 0) AS total_revenue,
                COALESCE(
                    SUM(s.quantity * p.purchase_price), 0
                ) AS estimated_cost
            FROM sales s
            JOIN products p ON s.product_id = p.id
            {where}
        """, tuple(values))

        result = cursor.fetchone()

        revenue = float(result["total_revenue"] or 0)
        cost = float(result["estimated_cost"] or 0)

        return jsonify({
            "status": "success",
            "total_revenue": round(revenue, 2),
            "estimated_cost": round(cost, 2),
            "estimated_profit": round(revenue - cost, 2),
            "note": "Estimated profit uses current product purchase price."
        })

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

    finally:
        if cursor:
            cursor.close()
