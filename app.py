# app.py
from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import os
import uuid

app = Flask(__name__)
# Enable CORS for all routes, allowing our frontend to communicate with this backend
CORS(app)

DATA_FILE = 'data.json'

# --- Helper functions for data handling ---

def load_reports():
    """Loads missing person reports from the JSON file."""
    if not os.path.exists(DATA_FILE) or os.path.getsize(DATA_FILE) == 0:
        return []
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            # If the file is empty or malformed, return an empty list
            return []

def save_reports(reports):
    """Saves missing person reports to the JSON file."""
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(reports, f, indent=4)

# --- API Endpoints ---

@app.route('/reports', methods=['GET'])
def get_all_reports():
    """
    GET /reports
    Returns all missing person reports.
    """
    reports = load_reports()
    return jsonify(reports)

@app.route('/reports', methods=['POST'])
def add_report():
    """
    POST /reports
    Adds a new missing person report.
    Expects JSON data in the request body.
    """
    new_report_data = request.json
    if not new_report_data:
        return jsonify({"error": "Request must contain JSON data"}), 400

    reports = load_reports()

    # Generate a unique ID for the new report
    report_id = str(uuid.uuid4())

    # Define the structure of a new report
    report = {
        "id": report_id,
        "reporterName": new_report_data.get("reporterName"),
        "reporterContact": new_report_data.get("reporterContact"),
        "missingPersonName": new_report_data.get("missingPersonName"),
        "missingPersonAge": new_report_data.get("missingPersonAge"),
        "missingPersonLastSeenLocation": new_report_data.get("missingPersonLastSeenLocation"),
        "missingPersonDescription": new_report_data.get("missingPersonDescription"),
        "area": new_report_data.get("area"), # Used for officer assignment
        "assignedOfficerId": None, # Initially unassigned
        "status": "Reported", # Initial status
        "resolutionDetails": None,
        "timestamp": new_report_data.get("timestamp") # Add timestamp from frontend
    }

    # Basic validation (you can add more robust validation)
    if not all([report["reporterName"], report["missingPersonName"], report["missingPersonLastSeenLocation"], report["area"]]):
        return jsonify({"error": "Missing required fields"}), 400

    reports.append(report)
    save_reports(reports)
    return jsonify({"message": "Report added successfully", "reportId": report_id}), 201

@app.route('/reports/<report_id>/assign', methods=['PUT'])
def assign_officer(report_id):
    """
    PUT /reports/<report_id>/assign
    Assigns an officer to a specific report.
    Expects JSON data with 'officerId' in the request body.
    """
    assignment_data = request.json
    officer_id = assignment_data.get("officerId")

    if not officer_id:
        return jsonify({"error": "Officer ID is required for assignment"}), 400

    reports = load_reports()
    for report in reports:
        if report["id"] == report_id:
            report["assignedOfficerId"] = officer_id
            report["status"] = "Assigned"
            save_reports(reports)
            return jsonify({"message": f"Report {report_id} assigned to officer {officer_id}"})
    return jsonify({"error": "Report not found"}), 404

@app.route('/reports/<report_id>/resolve', methods=['PUT'])
def resolve_report(report_id):
    """
    PUT /reports/<report_id>/resolve
    Resolves a specific report.
    Expects JSON data with 'resolutionDetails' in the request body.
    """
    resolution_data = request.json
    resolution_details = resolution_data.get("resolutionDetails")

    if not resolution_details:
        return jsonify({"error": "Resolution details are required"}), 400

    reports = load_reports()
    for report in reports:
        if report["id"] == report_id:
            report["resolutionDetails"] = resolution_details
            report["status"] = "Resolved"
            save_reports(reports)
            return jsonify({"message": f"Report {report_id} resolved"})
    return jsonify({"error": "Report not found"}), 404

@app.route('/reports/<report_id>/close', methods=['PUT'])
def close_report(report_id):
    """
    PUT /reports/<report_id>/close
    Closes a specific report.
    """
    reports = load_reports()
    for report in reports:
        if report["id"] == report_id:
            report["status"] = "Closed"
            save_reports(reports)
            return jsonify({"message": f"Report {report_id} closed"})
    return jsonify({"error": "Report not found"}), 404

if __name__ == '__main__':
    # Create an empty data.json file if it doesn't exist
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump([], f) # Initialize with an empty JSON array
    app.run(debug=True) # Run in debug mode for development
