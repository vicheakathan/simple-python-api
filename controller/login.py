# login.py
import json
from flask import Blueprint, request, jsonify
import jwt
import datetime
from model.db import db_insert_data, db_get_data, db_get_data_v2
from model.user_model import Users
import bcrypt

login_bp = Blueprint('login', __name__)
SECRET_KEY = 'mysecretkey'

@login_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    # status, message, get_user_data = db_get_data_v2("users", "username", username)
    result = db_get_data_v2("users", "username", username)

    if not result.status:
        return jsonify({
            "message": result.message,
            "status": result.status,
        }), 401
    
    if not result.data:
        return jsonify({
            "message": "Invalid credentials",
            "status": False
        }), 401
    
    for user in result.data:
        if not decrypt_password(password, user['password']):
            return jsonify({
                "message": "Invalid credentials",
                "status": False
            }), 401
        
        if username == user['username'] and password == password:
            token = jwt.encode({
                "user": username,
                "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=1)
            }, SECRET_KEY, algorithm="HS256")

            return jsonify({
                "status": True,
                "message": "Login successful",
                "token": token
            })

@login_bp.route('/register', methods=['POST'])
def register():
    request_data = request.get_json()
    username = request_data.get('username')

    get_user_data = db_get_data("users", "username", username)
    if get_user_data:
        return jsonify({
            'status': False,
            'message': f'Username {username} is existed.'
        }), 400
    
    user_data = Users(request_data)
    user_data.password = encrypt_password(request_data.get('password'))
    is_insert = db_insert_data("users", user_data)
    if is_insert:
        return jsonify({
            'message': "You've successfully registered.",
            'status': True
        })

def encrypt_password(password: str) -> str:
    """Hashes a plain-text password using bcrypt."""
    password_bytes = password.encode('utf-8')
    hashed_password_bytes = bcrypt.hashpw(password_bytes, bcrypt.gensalt(12))
    
    return hashed_password_bytes.decode('utf-8')

def decrypt_password(password: str, hashed_password: str) -> bool:
    """Checks a plain-text password against a stored hash."""
    password_bytes = password.encode('utf-8')
    hashed_password_bytes = hashed_password.encode('utf-8')
    
    return bcrypt.checkpw(password_bytes, hashed_password_bytes)

def token_required(f):
    def wrapper(*args, **kwargs):
        token = None
        if 'Authorization' in request.headers:
            token = request.headers['Authorization'].replace("Bearer ", "")
        
        if not token:
            return jsonify({'error': 'Unauthorized!'}), 401

        try:
            jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'Unauthorized!'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'error': 'Invalid token!'}), 401

        return f(*args, **kwargs)
    
    wrapper.__name__ = f.__name__  # Fix Flask routing
    return wrapper