import uuid
from flask import Blueprint, jsonify, request
from controller.login import token_required
import json
from model.db import db_insert_data, db_get_data, db_update_data, db_delete_data
from model.user_model import Users

user_bp = Blueprint('user', __name__)

TABLE_NAME = 'users'

@user_bp.route('/api/user', methods=['GET'])
@token_required
def get():
    data = db_get_data(TABLE_NAME)
    return jsonify(data) 

@user_bp.route('/api/user', methods=['POST'])
@token_required
def insert():
    request_data = request.get_json()

    inserted_count = 0
    errors = ""

    for user_data in request_data:
        try:
            customer_obj = Users(user_data)
            if db_insert_data(TABLE_NAME, customer_obj):
                inserted_count += 1
            else:
                return jsonify({
                    "error": f"Failed to insert '{user_data.get('name')}' because email: '{user_data.get('email')}' is already exist",
                }), 500
        except Exception as e:
            return jsonify({
                "error": f"Error processing customer data: {str(e)}.",
            }), 500
    
    return jsonify({
        "message": f"Successfully inserted {inserted_count} data.",
        "data": request_data
    }), 201

@user_bp.route('/api/user/<id>', methods=['PUT'])
@token_required
def update(id):
    request_data = request.get_json()
    updated_customer = Customer(request_data)
    is_updated = db_update_data(TABLE_NAME, updated_customer, "customer_id", id)

    if not is_updated:
        return jsonify({"error": f"ID not found: {id}"}), 404
    
    return jsonify({
        f"status": "OK",
        "message" : "Updated successfully!",
        "data" : request_data
    })

@user_bp.route('/api/user/<id>', methods=['DELETE'])
@token_required
def delete(id):
    is_delete = db_delete_data(TABLE_NAME, 'customer_id', id)

    if not is_delete:
        return jsonify({"error": f"ID {id} not found."}), 404

    return jsonify({
        f"status": "OK",
        "message" : "Deleted successfully!",
    })