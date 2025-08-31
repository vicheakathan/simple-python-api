import uuid
from flask import Blueprint, jsonify, request
from controller.login import token_required
import json
from model.product_model import Products
from model.db import db_insert_data, db_get_data, db_update_data, db_delete_data

product_bp = Blueprint('product', __name__)

TABLE_NAME = 'products'

@product_bp.route('/api/product', methods=['GET'])
@token_required
def get():
    product = db_get_data(TABLE_NAME)
    
    return jsonify({
        'data': product,
        'total_records': len(product)
    })

@product_bp.route('/api/product', methods=['POST'])
@token_required
def insert():
    request_data = request.get_json()

    for data in request_data:
        product = Products(data)
        is_insert = db_insert_data(TABLE_NAME, product)

        if not is_insert:
            return jsonify({
                "status": False,
                "message": "Something went wrong."
            })

    return jsonify(request_data)

@product_bp.route('/api/product/<id>', methods=['PUT'])
@token_required
def update(id):
    request_data = request.get_json()
    product = Products(request_data)
    is_update = db_update_data(TABLE_NAME, product, 'id', id)
    if not is_update:
        return jsonify({
            "status": False,
            "message": "Fail update."
        })

    return jsonify({
        "status": True,
        "message" : "Updated successfully!",
        "data" : request_data
    })

@product_bp.route('/api/product/<id>', methods=['DELETE'])
@token_required
def delete(id):
    if not db_delete_data(TABLE_NAME, "id", id):
        return jsonify({
            "status": False,
            "message": f"Fail delete {id}."
        })
    
    return jsonify({
        "status": True,
        "message" : "Deleted successfully!",
    })