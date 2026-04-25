import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:5000/api"


def get_timestamp():
    return datetime.now().isoformat()


# Test Scenario 1: REAL THREAT - Elephant detected by both sensors
def test_real_threat():
    print("\n🔴 Testing: REAL THREAT scenario...")
    payload = {
        "fence": {
            "component": "fence",
            "timestamp": get_timestamp(),
            "confidence_score": 0.89,
            "label": "elephant_contact",
            "sensor_id": "node_001"
        },
        "acoustic": {
            "component": "acoustic",
            "timestamp": get_timestamp(),
            "confidence_score": 0.92,
            "label": "aggressive",
            "sensor_id": "node_001"
        }
    }
    response = requests.post(f"{BASE_URL}/fuse", json=payload)
    print(json.dumps(response.json(), indent=2))


# Test Scenario 2: FALSE ALARM - Environmental noise only
def test_false_alarm():
    print("\n🟢 Testing: FALSE ALARM scenario...")
    payload = {
        "fence": {
            "component": "fence",
            "timestamp": get_timestamp(),
            "confidence_score": 0.30,
            "label": "environmental_noise",
            "sensor_id": "node_001"
        },
        "acoustic": {
            "component": "acoustic",
            "timestamp": get_timestamp(),
            "confidence_score": 0.25,
            "label": "calm",
            "sensor_id": "node_001"
        }
    }
    response = requests.post(f"{BASE_URL}/fuse", json=payload)
    print(json.dumps(response.json(), indent=2))


# Test Scenario 3: UNCERTAIN - Only fence triggered
def test_uncertain():
    print("\n🟡 Testing: UNCERTAIN scenario...")
    payload = {
        "fence": {
            "component": "fence",
            "timestamp": get_timestamp(),
            "confidence_score": 0.75,
            "label": "elephant_contact",
            "sensor_id": "node_002"
        },
        "acoustic": {
            "component": "acoustic",
            "timestamp": get_timestamp(),
            "confidence_score": 0.20,
            "label": "calm",
            "sensor_id": "node_002"
        }
    }
    response = requests.post(f"{BASE_URL}/fuse", json=payload)
    print(json.dumps(response.json(), indent=2))


if __name__ == '__main__':
    print("🐘 Running Gaja-Saviya Fusion Simulations...")
    test_real_threat()
    test_false_alarm()
    test_uncertain()
    print("\n✅ All simulations complete!")