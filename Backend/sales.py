
from flask import Blueprint, request, jsonify
from database import mysql

sales_bp = Blueprint(
    "sales",
    __name__,
    url_prefix="/api/sales"
)


# RECORD STOCK MOVEMENT
def record_stock_movement(cursor, product_id, movement_type,
                          quantity_change, previous_stock, new_stock,
                          sale_id, notes):

    cursor.execute("""
        INSERT INTO stock_movements (
            product_id, movement_type, quantity_change,
            previous_stock, new_stock, reference_type,
            reference_id, notes
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        product_id,
        movement_type,
        quantity_change,
        previous_stock,
        new_stock,
        "SALE",
        sale_id,
        notes
    ))


# ADD SALE
@sales_bp.route("/", methods=["POST"])
def add_sale():
    cursor = None

    try:
        data = request.get_json() or {}

        product_id = data.get("product_id")
        quantity = data.get("quantity")
        total_amount = data.get("total_amount")

        if not all([product_id, quantity, total_amount]):
            return jsonify({
                "status": "error",
                "message": "All fields are required"
            }), 400

        product_id = int(product_id)
        quantity = int(quantity)
        total_amount = float(total_amount)

        if product_id <= 0 or quantity <= 0 or total_amount <= 0:
            return jsonify({
                "status": "error",
                "message": "Values must be greater than zero"
            }), 400

        cursor = mysql.connection.cursor()

        cursor.execute("""
            SELECT quantity FROM products
            WHERE id = %s FOR UPDATE
        """, (product_id,))

        product = cursor.fetchone()

        if not product:
            return jsonify({
                "status": "error",
                "message": "Product not found"
            }), 404

        previous_stock = product["quantity"]

        if previous_stock < quantity:
            return jsonify({
                "status": "error",
                "message": "Insufficient stock available",
                "available_stock": previous_stock
            }), 400

        new_stock = previous_stock - quantity

        cursor.execute("""
            INSERT INTO sales
            (product_id, quantity, total_amount, sale_date)
            VALUES (%s, %s, %s, NOW())
        """, (product_id, quantity, total_amount))

        sale_id = cursor.lastrowid

        cursor.execute("""
            UPDATE products
            SET quantity = %s
            WHERE id = %s
        """, (new_stock, product_id))

        record_stock_movement(
            cursor, product_id, "OUT", quantity,
            previous_stock, new_stock, sale_id,
            "Stock reduced through sale"
        )

        mysql.connection.commit()

        return jsonify({
            "status": "success",
            "message": "Sale added and stock movement recorded successfully",
            "sale_id": sale_id,
            "previous_stock": previous_stock,
            "new_stock": new_stock
        }), 201

    except Exception as e:
        mysql.connection.rollback()
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

    finally:
        if cursor:
            cursor.close()


# VIEW ALL SALES
@sales_bp.route("/", methods=["GET"])
def get_sales():
    cursor = None

    try:
        cursor = mysql.connection.cursor()

        cursor.execute("""
            SELECT
                s.id,
                s.product_id,
                p.product_name,
                s.quantity,
                s.total_amount,
                s.sale_date
            FROM sales s
            JOIN products p ON s.product_id = p.id
            ORDER BY s.id DESC
        """)

        sales = cursor.fetchall()

        return jsonify({
            "status": "success",
            "total_sales": len(sales),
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


# VIEW SINGLE SALE
@sales_bp.route("/<int:sale_id>", methods=["GET"])
def get_sale(sale_id):
    cursor = None

    try:
        cursor = mysql.connection.cursor()

        cursor.execute("""
            SELECT s.*, p.product_name
            FROM sales s
            JOIN products p ON s.product_id = p.id
            WHERE s.id = %s
        """, (sale_id,))

        sale = cursor.fetchone()

        if not sale:
            return jsonify({
                "status": "error",
                "message": "Sale not found"
            }), 404

        return jsonify({
            "status": "success",
            "sale": sale
        })

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

    finally:
        if cursor:
            cursor.close()


# UPDATE SALE
@sales_bp.route("/<int:sale_id>", methods=["PUT"])
def update_sale(sale_id):
    cursor = None

    try:
        data = request.get_json() or {}

        product_id = data.get("product_id")
        quantity = data.get("quantity")
        total_amount = data.get("total_amount")

        if not all([product_id, quantity, total_amount]):
            return jsonify({
                "status": "error",
                "message": "All fields are required"
            }), 400

        product_id = int(product_id)
        quantity = int(quantity)
        total_amount = float(total_amount)

        if product_id <= 0 or quantity <= 0 or total_amount <= 0:
            return jsonify({
                "status": "error",
                "message": "Values must be greater than zero"
            }), 400

        cursor = mysql.connection.cursor()

        cursor.execute("""
            SELECT product_id, quantity
            FROM sales
            WHERE id = %s FOR UPDATE
        """, (sale_id,))

        old_sale = cursor.fetchone()

        if not old_sale:
            return jsonify({
                "status": "error",
                "message": "Sale not found"
            }), 404

        old_product_id = old_sale["product_id"]
        old_quantity = old_sale["quantity"]

        # Lock involved products in a consistent order
        product_ids = sorted(set([old_product_id, product_id]))

        for pid in product_ids:
            cursor.execute("""
                SELECT id FROM products
                WHERE id = %s FOR UPDATE
            """, (pid,))

            if not cursor.fetchone():
                return jsonify({
                    "status": "error",
                    "message": "Product not found"
                }), 404

        # Restore previous sale stock
        cursor.execute("""
            SELECT quantity FROM products
            WHERE id = %s FOR UPDATE
        """, (old_product_id,))

        old_product = cursor.fetchone()
        old_previous_stock = old_product["quantity"]
        old_new_stock = old_previous_stock + old_quantity

        cursor.execute("""
            UPDATE products
            SET quantity = %s
            WHERE id = %s
        """, (old_new_stock, old_product_id))

        record_stock_movement(
            cursor, old_product_id, "IN", old_quantity,
            old_previous_stock, old_new_stock, sale_id,
            "Previous sale stock restored during update"
        )

        # Check stock for new sale
        cursor.execute("""
            SELECT quantity FROM products
            WHERE id = %s FOR UPDATE
        """, (product_id,))

        new_product = cursor.fetchone()
        previous_stock = new_product["quantity"]

        if previous_stock < quantity:
            mysql.connection.rollback()
            return jsonify({
                "status": "error",
                "message": "Insufficient stock available",
                "available_stock": previous_stock
            }), 400

        new_stock = previous_stock - quantity

        cursor.execute("""
            UPDATE products
            SET quantity = %s
            WHERE id = %s
        """, (new_stock, product_id))

        cursor.execute("""
            UPDATE sales
            SET product_id = %s,
                quantity = %s,
                total_amount = %s
            WHERE id = %s
        """, (product_id, quantity, total_amount, sale_id))

        record_stock_movement(
            cursor, product_id, "OUT", quantity,
            previous_stock, new_stock, sale_id,
            "New sale stock deducted during update"
        )

        mysql.connection.commit()

        return jsonify({
            "status": "success",
            "message": "Sale updated and stock movements recorded successfully",
            "sale_id": sale_id
        })

    except Exception as e:
        mysql.connection.rollback()
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

    finally:
        if cursor:
            cursor.close()


# DELETE SALE
@sales_bp.route("/<int:sale_id>", methods=["DELETE"])
def delete_sale(sale_id):
    cursor = None

    try:
        cursor = mysql.connection.cursor()

        cursor.execute("""
            SELECT product_id, quantity
            FROM sales
            WHERE id = %s FOR UPDATE
        """, (sale_id,))

        sale = cursor.fetchone()

        if not sale:
            return jsonify({
                "status": "error",
                "message": "Sale not found"
            }), 404

        product_id = sale["product_id"]
        quantity = sale["quantity"]

        cursor.execute("""
            SELECT quantity FROM products
            WHERE id = %s FOR UPDATE
        """, (product_id,))

        product = cursor.fetchone()

        if not product:
            return jsonify({
                "status": "error",
                "message": "Product not found"
            }), 404

        previous_stock = product["quantity"]
        new_stock = previous_stock + quantity

        cursor.execute("""
            UPDATE products
            SET quantity = %s
            WHERE id = %s
        """, (new_stock, product_id))

        record_stock_movement(
            cursor, product_id, "IN", quantity,
            previous_stock, new_stock, sale_id,
            "Stock restored after sale deletion"
        )

        cursor.execute(
            "DELETE FROM sales WHERE id = %s",
            (sale_id,)
        )

        mysql.connection.commit()

        return jsonify({
            "status": "success",
            "message": "Sale deleted and stock movement recorded successfully",
            "previous_stock": previous_stock,
            "new_stock": new_stock
        })

    except Exception as e:
        mysql.connection.rollback()
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

    finally:
        if cursor:
            cursor.close()
