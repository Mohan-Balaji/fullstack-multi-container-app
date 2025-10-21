from flask import Flask, request, jsonify
import mysql.connector
import time
from flask_cors import CORS
from mysql.connector import Error

app = Flask(__name__)
CORS(app)


# Database connection details
DB_CONFIG = {
    "host": "db", 
    "user": "root",
    "password": "rootpassword",
    "database": "testdb"
}

def create_database_and_tables():
    """Create database and tables if they don't exist"""
    try:
        # First connect without specifying database
        conn = mysql.connector.connect(
            host=DB_CONFIG["host"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"]
        )
        cursor = conn.cursor()
        
        # Create database if it doesn't exist
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}")
        print(f"✅ Database '{DB_CONFIG['database']}' created or already exists")
        
        cursor.close()
        conn.close()
        
        # Now connect to the specific database
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # Create users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        print("✅ Users table created or already exists")
        
        cursor.execute("SELECT COUNT(*) FROM users")
        count = cursor.fetchone()[0]
        
        if count == 0:
            cursor.execute("INSERT INTO users (name) VALUES ('Mohan'), ('Balaji'), ('Alice')")
            print("✅ Sample data inserted")
        
        conn.commit()
        cursor.close()
        conn.close()
        
        print("🎉 Database initialization completed successfully!")
        return True
        
    except Error as e:
        print(f"❌ Database initialization failed: {e}")
        return False

def wait_for_db():
    """Wait for database to be ready and initialize it"""
    for i in range(10):
        try:
            # Try to connect to MySQL server (without specific database)
            conn = mysql.connector.connect(
                host=DB_CONFIG["host"],
                user=DB_CONFIG["user"],
                password=DB_CONFIG["password"]
            )
            conn.close()
            print("✅ MySQL server is ready")
            
            # Now create database and tables
            if create_database_and_tables():
                return True
            else:
                return False
                
        except Error as e:
            print(f"⏳ Attempt {i+1}/10 - Waiting for database... ({str(e)})")
            time.sleep(3)
    
    print("❌ Failed to connect to database after multiple attempts")
    return False

# Initialize database when app starts
if wait_for_db():
    print("🚀 Starting Flask application...")
else:
    print("⚠️ Starting Flask application with possible database issues...")

# CREATE user
@app.route('/users', methods=['POST'])
def create_user():
    data = request.json
    name = data.get('name')
    if not name:
        return jsonify({"error": "Name is required"}), 400

    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO users (name) VALUES (%s)", (name,))
        conn.commit()
        user_id = cursor.lastrowid
        cursor.close()
        conn.close()
        return jsonify({"message": "User created successfully", "id": user_id}), 201
    except Error as e:
        return jsonify({"error": f"Database error: {str(e)}"}), 500

# READ all users
@app.route('/users', methods=['GET'])
def get_users():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, name, created_at FROM users")
        users = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(users)
    except Error as e:
        return jsonify({"error": f"Database error: {str(e)}"}), 500

# READ single user by ID
@app.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, name, created_at FROM users WHERE id = %s", (user_id,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        if not user:
            return jsonify({"error": "User not found"}), 404
        return jsonify(user)
    except Error as e:
        return jsonify({"error": f"Database error: {str(e)}"}), 500

# UPDATE user
@app.route('/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    data = request.json
    name = data.get('name')
    if not name:
        return jsonify({"error": "Name is required"}), 400

    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET name = %s WHERE id = %s", (name, user_id))
        conn.commit()
        affected_rows = cursor.rowcount
        cursor.close()
        conn.close()
        
        if affected_rows == 0:
            return jsonify({"error": "User not found"}), 404
        return jsonify({"message": "User updated successfully"})
    except Error as e:
        return jsonify({"error": f"Database error: {str(e)}"}), 500

# DELETE user
@app.route('/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
        conn.commit()
        affected_rows = cursor.rowcount
        cursor.close()
        conn.close()
        
        if affected_rows == 0:
            return jsonify({"error": "User not found"}), 404
        return jsonify({"message": "User deleted successfully"})
    except Error as e:
        return jsonify({"error": f"Database error: {str(e)}"}), 500

# Health check endpoint
@app.route('/health', methods=['GET'])
def health_check():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        cursor.close()
        conn.close()
        return jsonify({"status": "healthy", "database": "connected"})
    except Error as e:
        return jsonify({"status": "unhealthy", "error": str(e)}), 500

# Root endpoint
@app.route('/')
def home():
    return jsonify({
        "message": "Flask Users API", 
        "endpoints": {
            "GET /users": "Get all users",
            "POST /users": "Create new user",
            "GET /users/<id>": "Get user by ID", 
            "PUT /users/<id>": "Update user",
            "DELETE /users/<id>": "Delete user",
            "GET /health": "Health check"
        }
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)