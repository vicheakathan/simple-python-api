from binascii import Error
from dataclasses import asdict
from http.client import HTTPException
from typing import List
from flask import Blueprint, request, jsonify, abort
from datetime import datetime
import uuid
import json
from functools import wraps
from controller.login import token_required
import time
import requests
import os
from model.sale_model import Sales
from model.customer_model import Customers
from model.product_model import Products
from model.saleitem_model import Items
from model.payment_model import Payments
from model.db import batch_insert_transaction, db_delete_data,db_get_data, db_insert_data,db_update_data,db_get_all_sale, process_bulk_sale_transaction, select_data
from model.temp import SaleRecord
from pydantic import ValidationError

sale_bp = Blueprint('sale', __name__)

TABLE_NAME = 'sales'

def send_slack_notification(message: str, webhook_url: str):
    slack_data = {
        "text": f"Web Service Notification: {message}"
    }

    try:
        response = requests.post(
            webhook_url,
            data=json.dumps(slack_data),
            headers={'Content-Type': 'application/json'}
        )
        response.raise_for_status()
        print("Successfully sent notification to Slack.")
    except requests.exceptions.RequestException as e:
        print(f"Failed to send notification to Slack. Error: {e}")

@sale_bp.route('/api/sales', methods=['GET'])
@token_required
def get_all_sale_transaction():
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    customer = request.args.get('customer')

    sales = db_get_all_sale(start_date, end_date, customer)
    
    return jsonify({
        'data': sales,
        'total_records': len(sales)
    }), 200
    
@sale_bp.route('/api/sales', methods=['POST'])
@token_required
def add_sale_transaction():
    request_data = request.get_json()
    if not request_data:
        return jsonify({"error": "No data provided"}), 400
    if not isinstance(request_data, list):
        request_data = [request_data]
    
    for sale_record in request_data:
        # sale_record['customer_id'] = sale_record['customer'].get('id')
    
        item_data = sale_record.get('items', [])
        update_sale_price = 0
        update_sale_qty = 0
        if item_data:
            for sub_items in item_data:
                sub_items['price'] = sub_items['unit_price'] * sub_items['quantity']
                update_sale_price += sub_items['unit_price'] * sub_items['quantity']
                update_sale_qty += sub_items['quantity']

                # update product stock
                get_all_product = db_get_data("products", "id", sub_items['product_id'])
                for p in get_all_product:
                    p['stock_quantity'] -= sub_items['quantity']
                    update_product = Products(p)
                    if not db_update_data("products", update_product, "id", sub_items['product_id']):
                        return jsonify({"error": f"Failed to update stock: {update_product}"}), 500
                
        sale_record['price'] = update_sale_price
        sale_record['quantity'] = update_sale_qty
        
        # --- Insert Sale Record ---
        sale_obj = Sales(sale_record)
            
        tmp_result = db_insert_data("sales", sale_obj)
        if not tmp_result.status:
            return jsonify({
                "status": tmp_result.status,
                "message": tmp_result.message
            }), 500
        
        created_sale_id = sale_obj.id

        # --- Insert Items Record ---
        if item_data:
            for sub_items in item_data:
                sub_items['sale_id'] = created_sale_id
                item_obj = Items(sub_items)
                if not db_insert_data("items", item_obj):
                    return jsonify({"error": f"Failed to insert item for sale: {created_sale_id}"}), 500
    
        # ---  Insert Payment Record ---
        payment_data = sale_record.get('payment', {})
        if payment_data:
            payment_data['sale_id'] = created_sale_id
            payment_data['amount'] = update_sale_price
            payment_obj = Payments(payment_data)
            if not db_insert_data("payments", payment_obj):
                return jsonify({"error": f"Failed to insert payment for sale: {created_sale_id}"}), 500
            
    return jsonify({
        'status' : True,
        'message' : 'Sale Transaction added successfully!',
        'data' : request_data
    }), 200

def create_bulk_sales():
    request_data = request.get_json()
    if not request_data:
        return jsonify({"error": "No data provided"}), 400
    if not isinstance(request_data, list):
        request_data = [request_data]

    try:
        records = [SaleRecord.parse_obj(rec) for rec in request_data]
    except ValidationError as e:
        return jsonify({"error": "Invalid data format", "details": e.errors()}), 400

    try:
        all_product_ids = [str(item.product_id) for record in records for item in record.items]
        products = select_data("products", "id", all_product_ids)
        if not products:
            return jsonify({"error": "No matching products found in the database for the given IDs."}), 404
        products_map = {str(p['id']): p for p in products}

        # Prepare all data for the transaction
        stock_updates = []
        sales_to_insert = []
        items_to_insert = []
        payments_to_insert = []

        for record in records:
            # Check for stock availability
            for item in record.items:
                product_stock = products_map.get(str(item.product_id))
                if product_stock is None or product_stock['stock_quantity'] < item.quantity:
                    return jsonify({"error": f"Insufficient stock for product ID: {item.product_id}"}), 400
                stock_updates.append((item.quantity, str(item.product_id)))

            sale_id_str = str(uuid.uuid4())

            sales_to_insert.append((sale_id_str, record.date, record.item_name, record.price, str(record.customer_id), sum(item.quantity for item in record.items)))
            
            for item in record.items:
                items_to_insert.append((str(uuid.uuid4()), sale_id_str, item.unit_price, item.quantity, str(item.product_id)))

            payments_to_insert.append((str(uuid.uuid4()), record.payment.payment_method, record.payment.amount, sale_id_str))

        process_bulk_sale_transaction(stock_updates, sales_to_insert, items_to_insert, payments_to_insert)

        return jsonify({"message": f"Successfully processed {len(records)} sale records."})
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@sale_bp.route('/api/sales/<id>', methods=['PUT'])
@token_required
def update_sale_transaction(id):
    data = request.get_json()

    return jsonify({
        f"status": "OK",
        "message" : "Updated successfully!",
        "data" : data
    })

@sale_bp.route('/api/sales/<id>', methods=['DELETE'])
@token_required
def delete_sale_transaction(id):
    
    return jsonify({
        f"status": "OK",
        "message" : "Deleted successfully!",
    })
