
from flask import Blueprint, jsonify, request
from database import mysql
from datetime import date

purchases_bp = Blueprint("purchases", __name__, url_prefix="/api/purchases")


def validate_purchase_data(data):
    required_fields = [
        "product_id",
        "supplier_id",
        "quantity",
        "total_amount",
        "expiry_date"
    ]

    for field in required_fields:
        if field not in data or data[field] in (None, ""):
            return None, f"{field} is required"

    try:
        product_id = int(data["product_id"])
        supplier_id = int(data["supplier_id"])
        quantity = int(data["quantity"])
        total_amount = float(data["total_amount"])
        expiry_date = date.fromisoformat(str(data["expiry_date"]))

        if product_id <= 0 or supplier_id <= 0:
            return None, "Invalid product or supplier ID"

        if quantity <= 0:
            return None, "Quantity must be greater than zero"

        if total_amount <= 0:
            return None, "Total amount must be greater than zero"

        if expiry_date < date.today():
            return None, "Expiry date cannot be in the past"

        return {
            "product_id": product_id,
            "supplier_id": supplier_id,
            "quantity": quantity,
            "total_amount": total_amount,
            "expiry_date": expiry_date
        }, None

    except (ValueError, TypeError):
        return None, "Invalid purchase data or expiry date"


def record_stock_movement(
    cur, product_id, movement_type, quantity_change,
    previous_stock, new_stock, reference_id, notes
):
    cur.execute("""
        INSERT INTO stock_movements (
            product_id,
            movement_type,
            quantity_change,
            previous_stock,
            new_stock,
            reference_type,
            reference_id,
            notes
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        product_id,
        movement_type,
        quantity_change,
        previous_stock,
        new_stock,
        "PURCHASE",
        reference_id,
        notes
    ))


# --------------------------------------------------
# ADD PURCHASE
# --------------------------------------------------

@purchases_bp.route("/", methods=["POST"])
def add_purchase():
    data = request.get_json(silent=True) or {}
    purchase, error = validate_purchase_data(data)

    if error:
        return jsonify({"status": "error", "message": error}), 400

    cur = mysql.connection.cursor()

    try:
        cur.execute("""
            SELECT id, quantity
            FROM products
            WHERE id = %s
            FOR UPDATE
        """, (purchase["product_id"],))

        product = cur.fetchone()

        if not product:
            return jsonify({
                "status": "error",
                "message": "Product not found"
            }), 404

        cur.execute(
            "SELECT id FROM suppliers WHERE id = %s",
            (purchase["supplier_id"],)
        )

        if not cur.fetchone():
            return jsonify({
                "status": "error",
                "message": "Supplier not found"
            }), 404

        previous_stock = product["quantity"]
        new_stock = previous_stock + purchase["quantity"]

        cur.execute("""
            INSERT INTO purchases
            (product_id, supplier_id, quantity, total_amount, expiry_date)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            purchase["product_id"],
            purchase["supplier_id"],
            purchase["quantity"],
            purchase["total_amount"],
            purchase["expiry_date"]
        ))

        purchase_id = cur.lastrowid

        cur.execute("""
            UPDATE products
            SET quantity = %s
            WHERE id = %s
        """, (new_stock, purchase["product_id"]))

        record_stock_movement(
            cur,
            purchase["product_id"],
            "IN",
            purchase["quantity"],
            previous_stock,
            new_stock,
            purchase_id,
            "Stock added through purchase"
        )

        mysql.connection.commit()

        return jsonify({
            "status": "success",
            "purchase_id": purchase_id,
            "expiry_date": purchase["expiry_date"].isoformat(),
            "previous_stock": previous_stock,
            "new_stock": new_stock,
            "message": "Purchase added and stock movement recorded successfully"
        }), 201

    except Exception as e:
        mysql.connection.rollback()
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

    finally:
        cur.close()


# --------------------------------------------------
# GET ALL PURCHASES
# --------------------------------------------------

@purchases_bp.route("/", methods=["GET"])
def get_purchases():
    cur = mysql.connection.cursor()

    try:
        cur.execute("""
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
            ORDER BY p.id DESC
        """)

        purchases = cur.fetchall()

        return jsonify({
            "status": "success",
            "purchases": purchases
        }), 200

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

    finally:
        cur.close()


# --------------------------------------------------
# GET SINGLE PURCHASE
# --------------------------------------------------

@purchases_bp.route("/<int:purchase_id>", methods=["GET"])
def get_purchase(purchase_id):
    cur = mysql.connection.cursor()

    try:
        cur.execute("""
            SELECT
                p.*,
                pr.product_name,
                s.supplier_name
            FROM purchases p
            JOIN products pr ON p.product_id = pr.id
            JOIN suppliers s ON p.supplier_id = s.id
            WHERE p.id = %s
        """, (purchase_id,))

        purchase = cur.fetchone()

        if not purchase:
            return jsonify({
                "status": "error",
                "message": "Purchase not found"
            }), 404

        return jsonify({
            "status": "success",
            "purchase": purchase
        }), 200

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

    finally:
        cur.close()


# --------------------------------------------------
# UPDATE PURCHASE
# --------------------------------------------------

@purchases_bp.route("/<int:purchase_id>", methods=["PUT"])
def update_purchase(purchase_id):
    data = request.get_json(silent=True) or {}
    purchase, error = validate_purchase_data(data)

    if error:
        return jsonify({"status": "error", "message": error}), 400

    cur = mysql.connection.cursor()

    try:
        cur.execute("""
            SELECT *
            FROM purchases
            WHERE id = %s
            FOR UPDATE
        """, (purchase_id,))

        old_purchase = cur.fetchone()

        if not old_purchase:
            return jsonify({
                "status": "error",
                "message": "Purchase not found"
            }), 404

        old_product_id = old_purchase["product_id"]
        old_quantity = old_purchase["quantity"]
        new_product_id = purchase["product_id"]
        new_quantity = purchase["quantity"]

        product_ids = sorted(set([old_product_id, new_product_id]))

        products = {}

        for pid in product_ids:
            cur.execute("""
                SELECT id, quantity
                FROM products
                WHERE id = %s
                FOR UPDATE
            """, (pid,))

            row = cur.fetchone()

            if not row:
                return jsonify({
                    "status": "error",
                    "message": "Product not found"
                }), 404

            products[pid] = row["quantity"]

        cur.execute(
            "SELECT id FROM suppliers WHERE id = %s",
            (purchase["supplier_id"],)
        )

        if not cur.fetchone():
            return jsonify({
                "status": "error",
                "message": "Supplier not found"
            }), 404

        if old_product_id == new_product_id:
            previous_stock = products[old_product_id]
            new_stock = previous_stock + new_quantity - old_quantity

            if new_stock < 0:
                return jsonify({
                    "status": "error",
                    "message": "Cannot reduce purchase because stock is already used"
                }), 400

            cur.execute("""
                UPDATE products
                SET quantity = %s
                WHERE id = %s
            """, (new_stock, old_product_id))

            difference = new_quantity - old_quantity

            if difference != 0:
                record_stock_movement(
                    cur,
                    old_product_id,
                    "IN" if difference > 0 else "OUT",
                    abs(difference),
                    previous_stock,
                    new_stock,
                    purchase_id,
                    "Purchase updated"
                )

        else:
            old_previous = products[old_product_id]
            new_previous = products[new_product_id]

            if old_previous < old_quantity:
                return jsonify({
                    "status": "error",
                    "message": "Cannot update purchase because old stock is already used"
                }), 400

            old_new_stock = old_previous - old_quantity
            new_new_stock = new_previous + new_quantity

            cur.execute("""
                UPDATE products
                SET quantity = %s
                WHERE id = %s
            """, (old_new_stock, old_product_id))

            cur.execute("""
                UPDATE products
                SET quantity = %s
                WHERE id = %s
            """, (new_new_stock, new_product_id))

            record_stock_movement(
                cur,
                old_product_id,
                "OUT",
                old_quantity,
                old_previous,
                old_new_stock,
                purchase_id,
                "Purchase moved to another product"
            )

            record_stock_movement(
                cur,
                new_product_id,
                "IN",
                new_quantity,
                new_previous,
                new_new_stock,
                purchase_id,
                "Purchase moved from another product"
            )

        cur.execute("""
            UPDATE purchases
            SET product_id = %s,
                supplier_id = %s,
                quantity = %s,
                total_amount = %s,
                expiry_date = %s
            WHERE id = %s
        """, (
            new_product_id,
            purchase["supplier_id"],
            new_quantity,
            purchase["total_amount"],
            purchase["expiry_date"],
            purchase_id
        ))

        mysql.connection.commit()

        return jsonify({
            "status": "success",
            "message": "Purchase updated and stock movement recorded successfully"
        }), 200

    except Exception as e:
        mysql.connection.rollback()
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

    finally:
        cur.close()


# --------------------------------------------------
# DELETE PURCHASE
# --------------------------------------------------

@purchases_bp.route("/<int:purchase_id>", methods=["DELETE"])
def delete_purchase(purchase_id):
    cur = mysql.connection.cursor()

    try:
        cur.execute("""
            SELECT *
            FROM purchases
            WHERE id = %s
            FOR UPDATE
        """, (purchase_id,))

        purchase = cur.fetchone()

        if not purchase:
            return jsonify({
                "status": "error",
                "message": "Purchase not found"
            }), 404

        product_id = purchase["product_id"]
        quantity = purchase["quantity"]

        cur.execute("""
            SELECT quantity
            FROM products
            WHERE id = %s
            FOR UPDATE
        """, (product_id,))

        product = cur.fetchone()

        if not product or product["quantity"] < quantity:
            return jsonify({
                "status": "error",
                "message": "Cannot delete purchase because stock is already used"
            }), 400

        previous_stock = product["quantity"]
        new_stock = previous_stock - quantity

        cur.execute("""
            UPDATE products
            SET quantity = %s
            WHERE id = %s
        """, (new_stock, product_id))

        record_stock_movement(
            cur,
            product_id,
            "OUT",
            quantity,
            previous_stock,
            new_stock,
            purchase_id,
            "Stock removed after purchase deletion"
        )

        cur.execute(
            "DELETE FROM purchases WHERE id = %s",
            (purchase_id,)
        )

        mysql.connection.commit()

        return jsonify({
            "status": "success",
            "previous_stock": previous_stock,
            "new_stock": new_stock,
            "message": "Purchase deleted and stock movement recorded successfully"
        }), 200

    except Exception as e:
        mysql.connection.rollback()
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

    finally:
        cur.close()


# --------------------------------------------------
# EXPIRY DATE ALERTS
# --------------------------------------------------

@purchases_bp.route("/expiry-alerts", methods=["GET"])
def get_expiry_alerts():
    cur = mysql.connection.cursor()

    try:
        cur.execute("""
            SELECT
                p.id AS purchase_id,
                pr.product_name AS product_name,
                s.supplier_name AS supplier_name,
                p.quantity,
                p.expiry_date,
                DATEDIFF(p.expiry_date, CURDATE()) AS days_remaining,
                CASE
                    WHEN p.expiry_date < CURDATE()
                        THEN 'Expired'
                    WHEN p.expiry_date <= DATE_ADD(CURDATE(), INTERVAL 30 DAY)
                        THEN 'Expiring Soon'
                    ELSE 'Safe'
                END AS expiry_status
            FROM purchases p
            JOIN products pr ON p.product_id = pr.id
            JOIN suppliers s ON p.supplier_id = s.id
            WHERE p.expiry_date IS NOT NULL
            ORDER BY p.expiry_date ASC
        """)

        rows = cur.fetchall()

        return jsonify({
            "status": "success",
            "total": len(rows),
            "expiry_alerts": rows
        }), 200

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

    finally:
        cur.close()
