
from flask import Blueprint, request, jsonify
from database import mysql

products_bp = Blueprint("products", __name__, url_prefix="/api/products")


# 1. Add Product
@products_bp.route("/", methods=["POST"])
def add_product():
    data = request.get_json(silent=True) or {}

    product_name = data.get("product_name")
    sku = data.get("sku")

    if not product_name or not sku:
        return jsonify({
            "status": "error",
            "message": "Product name and SKU are required"
        }), 400

    try:
        cursor = mysql.connection.cursor()

        cursor.execute("""
            INSERT INTO products
            (product_name, sku, category, purchase_price,
             selling_price, quantity, minimum_stock, supplier_id)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            product_name,
            sku,
            data.get("category"),
            data.get("purchase_price", 0),
            data.get("selling_price", 0),
            data.get("quantity", 0),
            data.get("minimum_stock", 5),
            data.get("supplier_id") or None
        ))

        mysql.connection.commit()
        product_id = cursor.lastrowid
        cursor.close()

        return jsonify({
            "status": "success",
            "message": "Product added successfully",
            "product_id": product_id
        }), 201

    except Exception as e:
        mysql.connection.rollback()
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 400


# 2. View All Products
@products_bp.route("/", methods=["GET"])
def get_products():
    try:
        cursor = mysql.connection.cursor()

        cursor.execute("""
            SELECT p.*, s.supplier_name
            FROM products p
            LEFT JOIN suppliers s ON p.supplier_id = s.id
            ORDER BY p.id DESC
        """)

        products = cursor.fetchall()
        cursor.close()

        return jsonify({
            "status": "success",
            "total_products": len(products),
            "products": products
        })

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


# 3. Get Single Product
@products_bp.route("/<int:product_id>", methods=["GET"])
def get_product(product_id):
    cursor = mysql.connection.cursor()

    cursor.execute(
        "SELECT * FROM products WHERE id = %s",
        (product_id,)
    )

    product = cursor.fetchone()
    cursor.close()

    if not product:
        return jsonify({
            "status": "error",
            "message": "Product not found"
        }), 404

    return jsonify({
        "status": "success",
        "product": product
    })


# 4. Update Product
@products_bp.route("/<int:product_id>", methods=["PUT"])
def update_product(product_id):
    data = request.get_json(silent=True) or {}

    allowed_fields = [
        "product_name",
        "sku",
        "category",
        "purchase_price",
        "selling_price",
        "quantity",
        "minimum_stock",
        "supplier_id"
    ]

    updates = {
        key: value for key, value in data.items()
        if key in allowed_fields
    }

    if not updates:
        return jsonify({
            "status": "error",
            "message": "No valid fields provided"
        }), 400

    try:
        cursor = mysql.connection.cursor()

        cursor.execute(
            "SELECT id FROM products WHERE id = %s",
            (product_id,)
        )

        if not cursor.fetchone():
            cursor.close()
            return jsonify({
                "status": "error",
                "message": "Product not found"
            }), 404

        set_clause = ", ".join(
            f"{field} = %s" for field in updates
        )

        values = [
            None if key == "supplier_id" and value == "" else value
            for key, value in updates.items()
        ]

        cursor.execute(
            f"UPDATE products SET {set_clause} WHERE id = %s",
            (*values, product_id)
        )

        mysql.connection.commit()
        cursor.close()

        return jsonify({
            "status": "success",
            "message": "Product updated successfully"
        })

    except Exception as e:
        mysql.connection.rollback()
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 400


# 5. Delete Product
@products_bp.route("/<int:product_id>", methods=["DELETE"])
def delete_product(product_id):
    try:
        cursor = mysql.connection.cursor()

        cursor.execute(
            "DELETE FROM products WHERE id = %s",
            (product_id,)
        )

        if cursor.rowcount == 0:
            cursor.close()
            return jsonify({
                "status": "error",
                "message": "Product not found"
            }), 404

        mysql.connection.commit()
        cursor.close()

        return jsonify({
            "status": "success",
            "message": "Product deleted successfully"
        })

    except Exception as e:
        mysql.connection.rollback()
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 400


# 6. Search Products
@products_bp.route("/search", methods=["GET"])
def search_products():
    search_term = request.args.get("q", "").strip()

    if not search_term:
        return jsonify({
            "status": "error",
            "message": "Please enter a search term"
        }), 400

    cursor = mysql.connection.cursor()

    cursor.execute("""
        SELECT * FROM products
        WHERE product_name LIKE %s
           OR sku LIKE %s
           OR category LIKE %s
        ORDER BY id DESC
    """, (
        f"%{search_term}%",
        f"%{search_term}%",
        f"%{search_term}%"
    ))

    results = cursor.fetchall()
    cursor.close()

    return jsonify({
        "status": "success",
        "total_results": len(results),
        "products": results
    })


# 7. Low Stock Detection
@products_bp.route("/low-stock", methods=["GET"])
def low_stock_products():
    cursor = mysql.connection.cursor()

    cursor.execute("""
        SELECT * FROM products
        WHERE quantity <= minimum_stock
        ORDER BY quantity ASC
    """)

    results = cursor.fetchall()
    cursor.close()

    return jsonify({
        "status": "success",
        "low_stock_count": len(results),
        "products": results
    })
