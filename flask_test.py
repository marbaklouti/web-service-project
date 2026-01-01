from flask import Flask, jsonify
app = Flask(__name__)

@app.route("/")
def home():
    return jsonify({"message": "Flask is working!", "status": "success"})

@app.route("/test")
def test():
    return jsonify({"test": "OK", "port": 5001})

if __name__ == "__main__":
    print("🚀 Starting Flask test server...")
    print("🌐 Open: http://localhost:5001")
    print("📌 Test: http://localhost:5001/test")
    app.run(debug=True, port=5001, use_reloader=False)
