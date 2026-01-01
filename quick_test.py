from flask import Flask, jsonify
app = Flask(__name__)

@app.route("/test")
def test():
    return jsonify({"message": "Test on port 5001"})

if __name__ == "__main__":
    print("Running on port 5001...")
    app.run(debug=True, port=5001, use_reloader=False)
