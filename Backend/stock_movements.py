
from flask import Blueprint, jsonify
from database import mysql

stock_movements_bp = Blueprint(
    "stock_movements",
    __name__,
    url_prefix="/api/stock-movements"
)


# VIEW ALL STOCK MOVEMENTS
@stock_movements_bp.route("/", methods=["GET"])
def get_stock_movements():

    cur = mysql.connection.cursor()

    try:
        cur.execute("""
            SELECT
                sm.id,
                sm.product_id,
                p.product_name,
                sm.movement_type,
                sm.quantity_change,
                sm.previous_stock,
                sm.new_stock,
                sm.reference_type,
                sm.reference_id,
                sm.notes,
                sm.created_at
            FROM stock_movements sm
            JOIN products p ON sm.product_id = p.id
            ORDER BY sm.id DESC
        """)

        movements = cur.fetchall()

        return jsonify({
            "status": "success",
            "total_movements": len(movements),
            "movements": movements
        }), 200

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

    finally:
        cur.close()


# VIEW MOVEMENTS BY PRODUCT
@stock_movements_bp.route(
    "/product/<int:product_id>",
    methods=["GET"]
)
def get_product_movements(product_id):

    cur = mysql.connection.cursor()

    try:
        cur.execute("""
            SELECT
                sm.id,
                sm.product_id,
                p.product_name,
                sm.movement_type,
                sm.quantity_change,
                sm.previous_stock,
                sm.new_stock,
                sm.reference_type,
                sm.reference_id,
                sm.notes,
                sm.created_at
            FROM stock_movements sm
            JOIN products p ON sm.product_id = p.id
            WHERE sm.product_id = %s
            ORDER BY sm.id DESC
        """, (product_id,))

        movements = cur.fetchall()

        return jsonify({
            "status": "success",
            "product_id": product_id,
            "total_movements": len(movements),
            "movements": movements
        }), 200

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

    finally:
        cur.close()
