import json
from flask import Blueprint, request, jsonify
import datetime
from controller.login import token_required
from model.db import db_get_data_everyday_of_the_month, db_get_data_every_month_of_the_year

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/api/sale_every_day', methods=['GET'])
@token_required
def everyday():
    month = request.args.get('month') or 0
    month_int = int(month)

    result = db_get_data_everyday_of_the_month(month_int)

    if not result.status:
        return jsonify({
            'status': result.status,
            'message': result.message
        })

    return jsonify(result.data)

@dashboard_bp.route('/api/sale_every_month', methods=['GET'])
@token_required
def everymonth():

    result = db_get_data_every_month_of_the_year()

    if not result.status:
        return jsonify({
            'status': result.status,
            'message': result.message
        })

    return jsonify(result.data)


@dashboard_bp.route('/api/get_sale_order', methods=['GET'])
@token_required
def f():
    return jsonify()

