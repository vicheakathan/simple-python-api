import uuid
from flask import Blueprint, jsonify, request
from controller.login import token_required
import json
from model.db import db_insert_data, db_get_data, db_update_data, db_delete_data
from model.category_model import Categories

category_bp = Blueprint('category', __name__)

TABLE_NAME = 'categories'

@category_bp.route('/api/category', methods=['GET'])
@token_required
def get():
    data = db_get_data(TABLE_NAME)
    
    return jsonify({
        'data': data,
        'total_records': len(data)
    })

@category_bp.route('/api/category', methods=['POST'])
@token_required
def insert():
    request_data = request.get_json()

    for data in request_data:
        category = Categories(data)
        is_insert = db_insert_data(TABLE_NAME, category)

        if not is_insert:
            return jsonify({
                "status": False,
                "message": "Something went wrong."
            })

    return jsonify(request_data)

@category_bp.route('/api/category/<id>', methods=['PUT'])
@token_required
def update(id):
    request_data = request.get_json()
    category = Categories(request_data)
    is_update = db_update_data(TABLE_NAME, category, 'id', id)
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

@category_bp.route('/api/category/<id>', methods=['DELETE'])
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