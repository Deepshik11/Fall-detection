from flask import Flask, jsonify, request
from flask_cors import CORS, cross_origin
import random, time, threading, datetime

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}}, supports_credentials=True)

# In-memory data
patients = []
alerts = []
acknowledged_alerts = []

@app.route("/patients", methods=["GET"])
@cross_origin()
def get_patients():
    return jsonify(patients)

@app.route("/patients", methods=["POST", "OPTIONS"])
@cross_origin()
def add_patient():
    if request.method == "OPTIONS":
        return _build_cors_preflight_response()

    data = request.json
    patients.append({
        "name": data.get("name"),
        "bed": data.get("bed"),
        "ring_id": data.get("ring_id"),
        "status": data.get("status", "connected")  # ✅ save status (default = connected)
    })
    return jsonify({"message": "Patient added"}), 201

@app.route("/patients/<ring_id>", methods=["DELETE", "OPTIONS"])
@cross_origin()
def delete_patient(ring_id):
    if request.method == "OPTIONS":
        return _build_cors_preflight_response()
    global patients
    patients = [p for p in patients if p["ring_id"] != ring_id]
    return jsonify({"message": "Patient deleted"})

@app.route("/health-status", methods=["GET"])
@cross_origin()
def health_status():
    """Always return status for every patient."""
    status_list = []
    for p in patients:
        # Check if patient currently has an alert
        active_alert = next((a for a in alerts if a["name"] == p["name"] and a["bed"] == p["bed"]), None)
        if active_alert:
            status_list.append({
                "name": p["name"],
                "bed": p["bed"],
                "bp": active_alert["bp"],
                "hr": active_alert["hr"],
                "problem": active_alert["problem"],
                "status": "occupied"  
            })
        else:
            status_list.append({
                "name": p["name"],
                "bed": p["bed"],
                "bp": None,
                "hr": None,
                "problem": None,
                "status": "connected"  # ✅ healthy
            })
    return jsonify(status_list)

def generate_fake_health_data():
    global alerts
    while True:
        new_alerts = []
        for p in patients:
            bp = random.randint(90, 180)
            hr = random.randint(50, 140)
            if bp > 140 or hr > 120:
                already_ack = any(a["name"] == p["name"] and a["bed"] == p["bed"] for a in acknowledged_alerts)
                if not already_ack:
                    new_alerts.append({
                        "name": p["name"],
                        "bed": p["bed"],
                        "bp": bp,
                        "hr": hr,
                        "problem": "High BP" if bp > 140 else "High Heart Rate"
                    })
        alerts[:] = new_alerts
        time.sleep(5)

def _build_cors_preflight_response():
    response = jsonify({'status': 'OK'})
    response.headers.add("Access-Control-Allow-Origin", "*")
    response.headers.add("Access-Control-Allow-Headers", "Content-Type")
    response.headers.add("Access-Control-Allow-Methods", "GET, POST, DELETE, OPTIONS")
    return response, 200

threading.Thread(target=generate_fake_health_data, daemon=True).start()

if __name__ == "__main__":
    app.run(port=5001, debug=True)
