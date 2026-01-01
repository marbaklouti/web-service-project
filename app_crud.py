# app_crud.py - Complete CRUD API with GET, POST, PUT, DELETE
from flask import Flask, request, jsonify

app = Flask(__name__)

# Sample data
specializations = [
    {"id": 1, "name": "IT", "course_items": [{"name": "Web Services", "type": "Mandatory"}]},
    {"id": 2, "name": "Computer Science", "course_items": []}
]

# GET all specializations
@app.get("/specializations")
def get_specializations():
    return jsonify({"specializations": specializations})

# GET single specialization by ID
@app.get("/specializations/<int:spec_id>")
def get_specialization(spec_id):
    specialization = next((s for s in specializations if s["id"] == spec_id), None)
    if specialization:
        return jsonify(specialization)
    return jsonify({"message": "Specialization not found"}), 404

# POST create new specialization
@app.post("/specializations")
def create_specialization():
    request_data = request.get_json()
    
    if not request_data or "name" not in request_data:
        return jsonify({"message": "Name is required"}), 400
    
    new_id = max([s["id"] for s in specializations], default=0) + 1
    new_specialization = {
        "id": new_id,
        "name": request_data["name"],
        "course_items": request_data.get("course_items", [])
    }
    specializations.append(new_specialization)
    return jsonify(new_specialization), 201

# PUT update entire specialization
@app.put("/specializations/<int:spec_id>")
def update_specialization(spec_id):
    specialization = next((s for s in specializations if s["id"] == spec_id), None)
    if not specialization:
        return jsonify({"message": "Specialization not found"}), 404
    
    request_data = request.get_json()
    if not request_data:
        return jsonify({"message": "No data provided"}), 400
    
    # Update the specialization
    specialization["name"] = request_data.get("name", specialization["name"])
    specialization["course_items"] = request_data.get("course_items", specialization["course_items"])
    
    return jsonify(specialization)

# DELETE specialization
@app.delete("/specializations/<int:spec_id>")
def delete_specialization(spec_id):
    global specializations
    specialization = next((s for s in specializations if s["id"] == spec_id), None)
    if not specialization:
        return jsonify({"message": "Specialization not found"}), 404
    
    specializations = [s for s in specializations if s["id"] != spec_id]
    return jsonify({"message": "Specialization deleted successfully"}), 200

if __name__ == '__main__':
    app.run(debug=True)