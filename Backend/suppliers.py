
from flask import Blueprint, request, jsonify
from database import mysql

suppliers_bp = Blueprint(
    "suppliers",
    __name__,
    url_prefix="/api/suppliers"
)


# ADD SUPPLIER
@suppliers_bp.route("/", methods=["POST"])
def add_supplier():
    try:
        data = request.get_json()

        supplier_name = data.get("supplier_name")
        phone = data.get("phone")
        email = data.get("email")
        address = data.get("address")

        if not supplier_name:
            return jsonify({
                "status": "error",
                "message": "Supplier name is required"
            }), 400

        cursor = mysql.connection.cursor()

        cursor.execute("""
            INSERT INTO suppliers
            (supplier_name, phone, email, address)
            VALUES (%s, %s, %s, %s)
        """, (supplier_name, phone, email, address))

        mysql.connection.commit()
        supplier_id = cursor.lastrowid
        cursor.close()

        return jsonify({
            "status": "success",
            "message": "Supplier added successfully",
            "supplier_id": supplier_id
        }), 201

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


# VIEW ALL SUPPLIERS
@suppliers_bp.route("/", methods=["GET"])
def get_suppliers():
    try:
        cursor = mysql.connection.cursor()

        cursor.execute("SELECT * FROM suppliers ORDER BY id DESC")
        suppliers = cursor.fetchall()

        cursor.close()

        return jsonify({
            "status": "success",
            "total_suppliers": len(suppliers),
            "suppliers": suppliers
        })

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


# VIEW SINGLE SUPPLIER
@suppliers_bp.route("/<int:supplier_id>", methods=["GET"])
def get_supplier(supplier_id):
    try:
        cursor = mysql.connection.cursor()

        cursor.execute(
            "SELECT * FROM suppliers WHERE id = %s",
            (supplier_id,)
        )

        supplier = cursor.fetchone()
        cursor.close()

        if not supplier:
            return jsonify({
                "status": "error",
                "message": "Supplier not found"
            }), 404

        return jsonify({
            "status": "success",
            "supplier": supplier
        })

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


# UPDATE SUPPLIER
@suppliers_bp.route("/<int:supplier_id>", methods=["PUT"])
def update_supplier(supplier_id):
    try:
        data = request.get_json()

        allowed_fields = [
            "supplier_name",
            "phone",
            "email",
            "address"
        ]

        updates = {
            key: data[key]
            for key in allowed_fields
            if key in data
        }

        if not updates:
            return jsonify({
                "status": "error",
                "message": "No valid fields provided"
            }), 400

        cursor = mysql.connection.cursor()

        cursor.execute(
            "SELECT id FROM suppliers WHERE id = %s",
            (supplier_id,)
        )

        if not cursor.fetchone():
            cursor.close()
            return jsonify({
                "status": "error",
                "message": "Supplier not found"
            }), 404

        set_clause = ", ".join(
            f"{field} = %s" for field in updates
        )

        values = list(updates.values())
        values.append(supplier_id)

        cursor.execute(
            f"UPDATE suppliers SET {set_clause} WHERE id = %s",
            tuple(values)
        )

        mysql.connection.commit()
        cursor.close()

        return jsonify({
            "status": "success",
            "message": "Supplier updated successfully"
        })

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


# DELETE SUPPLIER
@suppliers_bp.route("/<int:supplier_id>", methods=["DELETE"])
def delete_supplier(supplier_id):
    try:
        cursor = mysql.connection.cursor()

        cursor.execute(
            "SELECT id FROM suppliers WHERE id = %s",
            (supplier_id,)
        )

        if not cursor.fetchone():
            cursor.close()
            return jsonify({
                "status": "error",
                "message": "Supplier not found"
            }), 404

        cursor.execute(
            "DELETE FROM suppliers WHERE id = %s",
            (supplier_id,)
        )

        mysql.connection.commit()
        cursor.close()

        return jsonify({
            "status": "success",
            "message": "Supplier deleted successfully"
        })

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500
