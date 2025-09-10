from flask import Flask, jsonify, request
from flask_cors import CORS
import random, time, threading

app = Flask(__name__)
CORS(app)

# In-memory patient DB
patients = []
alerts = []

# =============================
# Patient Management Endpoints
# =============================

@app.route("/patients", methods=["GET"])
def get_patients():
    return jsonify(patients)

@app.route("/patients", methods=["POST"])
def add_patient():
    data = request.json
    patients.append({
        "name": data["name"],
        "bed": data["bed"],
        "ring_id": data["ring_id"]
    })
    return jsonify({"message": "Patient added"}), 201

@app.route("/patients/<ring_id>", methods=["DELETE"])
def delete_patient(ring_id):
    global patients
    patients = [p for p in patients if p["ring_id"] != ring_id]
    return jsonify({"message": "Patient deleted"})

# =============================
# Health Alerts Endpoint
# =============================

@app.route("/health-status", methods=["GET"])
def health_status():
    return jsonify(alerts)

# =============================
# Background Health Data Simulation
# =============================

def generate_fake_health_data():
    global alerts
    while True:
        alerts = []
        for p in patients:
            bp = random.randint(90, 180)  # simulate blood pressure
            hr = random.randint(50, 140)  # simulate heart rate

            if bp > 140 or hr > 120:  # abnormal condition
                alerts.append({
                    "name": p["name"],
                    "bed": p["bed"],
                    "bp": bp,
                    "hr": hr,
                    "problem": "High BP" if bp > 140 else "High Heart Rate"
                })
        time.sleep(5)

# Start background thread
threading.Thread(target=generate_fake_health_data, daemon=True).start()

if __name__ == "__main__":
    app.run(port=5001)
