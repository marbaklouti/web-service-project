"""
test_insomnia.py
Flask API for testing Insomnia + DB Browser with SQLite
"""
from flask import Flask, request, jsonify
import sqlite3
from pathlib import Path
import os

app = Flask(__name__)

# Database path - will be created in your project folder
DB_PATH = Path("insomnia_test.db")

def init_db():
    """Create database and tables"""
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()
    
    # Create specializations table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS specializations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create course_items table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS course_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            type TEXT NOT NULL,
            specialization_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (specialization_id) REFERENCES specializations(id)
        )
    ''')
    
    conn.commit()
    conn.close()
    print(f"✅ Database created at: {DB_PATH.absolute()}")

@app.route('/specialization', methods=['POST'])
def create_specialization():
    """Create a new specialization"""
    data = request.get_json()
    
    if not data or 'name' not in data:
        return jsonify({'error': 'Name is required'}), 400
    
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            "INSERT INTO specializations (name) VALUES (?)",
            (data['name'],)
        )
        spec_id = cursor.lastrowid
        conn.commit()
        
        print(f"\n🎯 SPECIALIZATION CREATED:")
        print(f"   ID: {spec_id}")
        print(f"   Name: {data['name']}")
        print(f"   Database: {DB_PATH}")
        
        return jsonify({
            'id': spec_id,
            'name': data['name'],
            'message': f'Specialization created! Open in DB Browser: {DB_PATH}'
        })
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Specialization already exists'}), 400
    finally:
        conn.close()

@app.route('/course_item', methods=['POST'])
def create_course_item():
    """Create a new course item"""
    data = request.get_json()
    
    # Validate required fields
    required_fields = ['name', 'type', 'specialization_id']
    if not data or not all(field in data for field in required_fields):
        return jsonify({'error': 'name, type, and specialization_id are required'}), 400
    
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()
    
    # Check if specialization exists
    cursor.execute("SELECT id FROM specializations WHERE id = ?", (data['specialization_id'],))
    if not cursor.fetchone():
        return jsonify({'error': 'Specialization not found'}), 404
    
    try:
        cursor.execute('''
            INSERT INTO course_items (name, type, specialization_id)
            VALUES (?, ?, ?)
        ''', (data['name'], data['type'], data['specialization_id']))
        
        item_id = cursor.lastrowid
        conn.commit()
        
        print(f"\n🎯 COURSE ITEM CREATED:")
        print(f"   ID: {item_id}")
        print(f"   Name: {data['name']}")
        print(f"   Type: {data['type']}")
        print(f"   Specialization ID: {data['specialization_id']}")
        
        return jsonify({
            'id': item_id,
            'name': data['name'],
            'type': data['type'],
            'specialization_id': data['specialization_id'],
            'message': f'Course item created! Open in DB Browser: {DB_PATH}'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

@app.route('/specializations', methods=['GET'])
def get_specializations():
    """Get all specializations"""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row  # Get columns by name
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM specializations ORDER BY id")
    rows = cursor.fetchall()
    conn.close()
    
    return jsonify([dict(row) for row in rows])

@app.route('/course_items', methods=['GET'])
def get_course_items():
    """Get all course items"""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM course_items ORDER BY id")
    rows = cursor.fetchall()
    conn.close()
    
    return jsonify([dict(row) for row in rows])

@app.route('/view', methods=['GET'])
def view_html():
    """HTML view of database"""
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM specializations")
    specs = cursor.fetchall()
    
    cursor.execute("SELECT * FROM course_items")
    courses = cursor.fetchall()
    
    conn.close()
    
    # Create HTML response
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>📊 Database Viewer - Insomnia Test</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                margin: 20px;
                background: #f5f5f5;
            }}
            .container {{
                max-width: 1200px;
                margin: 0 auto;
                background: white;
                padding: 20px;
                border-radius: 10px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            }}
            h1 {{
                color: #333;
                border-bottom: 2px solid #4CAF50;
                padding-bottom: 10px;
            }}
            h2 {{
                color: #555;
                margin-top: 30px;
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                margin: 20px 0;
            }}
            th, td {{
                border: 1px solid #ddd;
                padding: 12px;
                text-align: left;
            }}
            th {{
                background-color: #4CAF50;
                color: white;
            }}
            tr:nth-child(even) {{
                background-color: #f9f9f9;
            }}
            tr:hover {{
                background-color: #f1f1f1;
            }}
            .count {{
                background: #4CAF50;
                color: white;
                padding: 2px 8px;
                border-radius: 12px;
                font-size: 14px;
            }}
            .info {{
                background: #e7f3fe;
                border-left: 4px solid #2196F3;
                padding: 15px;
                margin: 20px 0;
                border-radius: 4px;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>📊 Database Viewer - Insomnia Test</h1>
            
            <div class="info">
                <strong>Database Location:</strong> {DB_PATH.absolute()}<br>
                <strong>How to use:</strong>
                <ol>
                    <li>Use Insomnia to POST data to the API endpoints</li>
                    <li>Refresh this page to see updates</li>
                    <li>Open DB Browser and load the database file</li>
                </ol>
            </div>
            
            <h2>Specializations <span class="count">{len(specs)}</span></h2>
            <table>
                <tr>
                    <th>ID</th>
                    <th>Name</th>
                    <th>Created At</th>
                </tr>
    """
    
    for spec in specs:
        html += f"""
                <tr>
                    <td>{spec[0]}</td>
                    <td>{spec[1]}</td>
                    <td>{spec[2]}</td>
                </tr>
        """
    
    html += f"""
            </table>
            
            <h2>Course Items <span class="count">{len(courses)}</span></h2>
            <table>
                <tr>
                    <th>ID</th>
                    <th>Name</th>
                    <th>Type</th>
                    <th>Specialization ID</th>
                    <th>Created At</th>
                </tr>
    """
    
    for course in courses:
        html += f"""
                <tr>
                    <td>{course[0]}</td>
                    <td>{course[1]}</td>
                    <td>{course[2]}</td>
                    <td>{course[3]}</td>
                    <td>{course[4]}</td>
                </tr>
        """
    
    html += """
            </table>
            
            <div class="info">
                <strong>API Endpoints:</strong><br>
                <ul>
                    <li><code>POST /specialization</code> - Create new specialization</li>
                    <li><code>POST /course_item</code> - Create new course item</li>
                    <li><code>GET /specializations</code> - Get all specializations (JSON)</li>
                    <li><code>GET /course_items</code> - Get all course items (JSON)</li>
                </ul>
            </div>
        </div>
    </body>
    </html>
    """
    
    return html

@app.route('/', methods=['GET'])
def home():
    """Home page with instructions"""
    return """
    <html>
    <head><title>Insomnia + DB Browser Test</title></head>
    <body style="font-family: Arial; margin: 40px;">
        <h1>🚀 Insomnia + DB Browser Test Server</h1>
        <p>Database: <code>insomnia_test.db</code></p>
        
        <h2>📊 View Database:</h2>
        <ul>
            <li><a href="/view">HTML View</a> - See all data in browser</li>
            <li><a href="/specializations">JSON: Specializations</a></li>
            <li><a href="/course_items">JSON: Course Items</a></li>
        </ul>
        
        <h2>🔗 API Endpoints for Insomnia:</h2>
        <pre>
POST http://localhost:5000/specialization
{
    "name": "Computer Science"
}

POST http://localhost:5000/course_item
{
    "name": "Data Structures",
    "type": "Core",
    "specialization_id": 1
}
        </pre>
        
        <h2>📁 Open in DB Browser:</h2>
        <p>Open DB Browser and load: <code>""" + str(DB_PATH.absolute()) + """</code></p>
    </body>
    </html>
    """

if __name__ == '__main__':
    # Initialize database
    print("🚀 Starting Insomnia + DB Browser Test Server...")
    print("="*60)
    init_db()
    
    print("\n📊 Available Routes:")
    print("   Home:        http://localhost:5000/")
    print("   HTML View:   http://localhost:5000/view")
    print("   Specializations (JSON): http://localhost:5000/specializations")
    print("   Course Items (JSON):    http://localhost:5000/course_items")
    
    print("\n🔗 Insomnia POST Endpoints:")
    print("   POST http://localhost:5000/specialization")
    print("   POST http://localhost:5000/course_item")
    
    print("\n📁 Database Location:")
    print(f"   {DB_PATH.absolute()}")
    
    print("\n💡 Instructions:")
    print("   1. Use Insomnia to POST data")
    print("   2. View data at http://localhost:5000/view")
    print("   3. Open DB Browser and load the database file")
    print("="*60)
    print("✅ Server is running! Press Ctrl+C to stop.\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)