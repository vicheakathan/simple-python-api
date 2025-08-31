import uuid
from flask import Blueprint, jsonify, request
import mysql
from controller.login import token_required
import json
from model.db import db_insert_data, db_get_data, db_update_data, db_delete_data
from model.customer_model import Customers

customerf_bp = Blueprint('customer', __name__)

TABLE_NAME = 'customers'


@customerf_bp.route('/api/customer', methods=['GET'])
# @token_required
def get():
    data = db_get_data(TABLE_NAME)
    return jsonify(data)

@customerf_bp.route('/api/customer', methods=['POST'])
@token_required
def insert():
    request_data = request.get_json()

    inserted_count = 0
    errors = ""

    for customer_data in request_data:
        try:
            customer_obj = Customers(customer_data)
            if db_insert_data(TABLE_NAME, customer_obj):
                inserted_count += 1
            else:
                return jsonify({
                    "error": f"Failed to insert customer '{customer_data.get('name')}' because email: '{customer_data.get('email')}' is already exist",
                }), 500
        except Exception as e:
            return jsonify({
                "error": f"Error processing customer data: {str(e)}.",
            }), 500
    
    return jsonify({
        "message": f"Successfully inserted {inserted_count} data.",
        "data": request_data
    }), 201

@customerf_bp.route('/api/customer/<id>', methods=['PUT'])
@token_required
def update(id):
    request_data = request.get_json()
    updated_customer = Customers(request_data)
    is_updated = db_update_data(TABLE_NAME, updated_customer, "id", id)

    if not is_updated:
        return jsonify({"error": f"ID not found: {id}"}), 404
    
    return jsonify({
        f"status": "OK",
        "message" : "Updated successfully!",
        "data" : request_data
    })

@customerf_bp.route('/api/customer/<id>', methods=['DELETE'])
@token_required
def delete(id):
    is_delete = db_delete_data(TABLE_NAME, 'id', id)

    if not is_delete:
        return jsonify({"error": f"ID {id} not found."}), 404

    return jsonify({
        f"status": "OK",
        "message" : "Deleted successfully!",
    })