# auth/routes.py - CREATE THIS FILE
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, create_refresh_token
from werkzeug.security import generate_password_hash, check_password_hash
import uuid
from datetime import datetime

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

# Simple in-memory user storage
users_db = {}

@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new user"""
    if not request.is_json:
        return jsonify({"error": "Missing JSON in request"}), 400
    
    data = request.json
    username = data.get('username')
    password = data.get('password')
    email = data.get('email')
    
    # Validate required fields
    if not username or not password or not email:
        return jsonify({
            "error": "Missing required fields",
            "required": ["username", "password", "email"]
        }), 400
    
    # Check if user already exists
    if username in users_db:
        return jsonify({
            "error": "Username already exists",
            "field": "username"
        }), 409
    
    # Create user
    user_id = str(uuid.uuid4())
    users_db[username] = {
        'id': user_id,
        'username': username,
        'email': email,
        'password_hash': generate_password_hash(password),
        'role': 'user',
        'active': True,
        'created_at': datetime.utcnow().isoformat(),
        'first_name': data.get('first_name'),
        'last_name': data.get('last_name')
    }
    
    return jsonify({
        "message": "User registered successfully",
        "user": {
            "id": user_id,
            "username": username,
            "email": email,
            "role": "user"
        },
        "status": "success"
    }), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    """Login user and return JWT tokens"""
    if not request.is_json:
        return jsonify({"error": "Missing JSON in request"}), 400
    
    username = request.json.get('username', '')
    password = request.json.get('password', '')
    
    # Default admin user (create if doesn't exist)
    if 'admin' not in users_db:
        users_db['admin'] = {
            'id': str(uuid.uuid4()),
            'username': 'admin',
            'email': 'admin@example.com',
            'password_hash': generate_password_hash('admin123'),
            'role': 'admin',
            'active': True,
            'created_at': datetime.utcnow().isoformat()
        }
    
    # Find user
    user = users_db.get(username)
    
    # Check credentials
    if not user or not check_password_hash(user['password_hash'], password):
        return jsonify({
            "error": "Invalid username or password",
            "status": "unauthorized"
        }), 401
    
    # Check if account is active
    if not user.get('active', True):
        return jsonify({
            "error": "Account is deactivated",
            "status": "forbidden"
        }), 403
    
    # Create JWT tokens
    access_token = create_access_token(
        identity=username,
        additional_claims={
            'role': user['role'],
            'email': user['email'],
            'user_id': user['id']
        }
    )
    
    refresh_token = create_refresh_token(identity=username)
    
    return jsonify({
        "access_token": access_token,
        "refresh_token": refresh_token,
        "user": {
            "username": username,
            "email": user['email'],
            "role": user['role']
        },
        "message": "Login successful",
        "status": "success"
    }), 200

@auth_bp.route('/profile', methods=['GET'])
def profile():
    """Placeholder for profile endpoint"""
    return jsonify({
        "message": "Profile endpoint - requires JWT",
        "endpoint": "/api/auth/profile"
    }), 200

@auth_bp.route('/health', methods=['GET'])
def auth_health():
    """Health check for auth routes"""
    return jsonify({
        "status": "healthy",
        "service": "authentication",
        "endpoints": ["/register", "/login", "/profile"]
    }), 200