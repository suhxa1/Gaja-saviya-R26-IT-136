from flask import Blueprint, request, jsonify
from models.schemas import SensorInput
from fusion.fusion_engine import fuse
from database.db_handler import save_result, get_all_results, get_recent_threats

fusion_bp = Blueprint('fusion', __name__)


@fusion_bp.route('/health', methods=['GET'])
def health():
    """Check if the API is running."""
    return jsonify({"status": "ok", "component": "Sensor Fusion - Gaja Saviya"}), 200


@fusion_bp.route('/fuse', methods=['POST'])
def fuse_inputs():
    """
    Main endpoint - receives fence and acoustic inputs and returns fusion result.

    Expected JSON body:
    {
        "fence": {
            "component": "fence",
            "timestamp": "2025-04-26T10:30:00",
            "confidence_score": 0.87,
            "label": "elephant_contact",
            "sensor_id": "node_001"
        },
        "acoustic": {
            "component": "acoustic",
            "timestamp": "2025-04-26T10:30:02",
            "confidence_score": 0.91,
            "label": "aggressive",
            "sensor_id": "node_001"
        }
    }
    """
    data = request.get_json()

    # Validate input
    if not data or 'fence' not in data or 'acoustic' not in data:
        return jsonify({"error": "Both 'fence' and 'acoustic' inputs are required."}), 400

    try:
        fence_input = SensorInput(**data['fence'])
        acoustic_input = SensorInput(**data['acoustic'])
    except TypeError as e:
        return jsonify({"error": f"Invalid input format: {str(e)}"}), 400

    # Run fusion
    result = fuse(fence_input, acoustic_input)

    # Save to database
    save_result(result)

    # Return result
    return jsonify({
        "timestamp": result.timestamp,
        "threat_status": result.threat_status,
        "severity_level": result.severity_level,
        "joint_confidence": result.joint_confidence,
        "fence_label": result.fence_label,
        "acoustic_label": result.acoustic_label,
        "sensor_id": result.sensor_id,
        "message": result.message
    }), 200


@fusion_bp.route('/results', methods=['GET'])
def get_results():
    """Get all fusion results from database."""
    results = get_all_results()
    return jsonify(results), 200


@fusion_bp.route('/threats', methods=['GET'])
def get_threats():
    """Get only real threat results."""
    threats = get_recent_threats()
    return jsonify(threats), 200