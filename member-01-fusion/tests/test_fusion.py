import pytest
from datetime import datetime
from models.schemas import SensorInput
from fusion.fusion_engine import fuse, determine_threat_status, is_within_time_window
from fusion.confidence_scorer import calculate_joint_confidence, determine_severity
from fusion.alert_manager import is_duplicate, register_alert, recent_alerts


# ─────────────────────────────────────────────
# HELPER: Create sample sensor inputs
# ─────────────────────────────────────────────

def make_fence(label="elephant_contact", score=0.89, sensor_id="node_001"):
    return SensorInput(
        component="fence",
        timestamp=datetime.now().isoformat(),
        confidence_score=score,
        label=label,
        sensor_id=sensor_id
    )

def make_acoustic(label="aggressive", score=0.92, sensor_id="node_001"):
    return SensorInput(
        component="acoustic",
        timestamp=datetime.now().isoformat(),
        confidence_score=score,
        label=label,
        sensor_id=sensor_id
    )


# ─────────────────────────────────────────────
# CONFIDENCE SCORER TESTS
# ─────────────────────────────────────────────

class TestConfidenceScorer:

    def test_joint_confidence_high(self):
        score = calculate_joint_confidence(0.89, 0.92)
        assert score == 0.905

    def test_joint_confidence_low(self):
        score = calculate_joint_confidence(0.30, 0.25)
        assert score == 0.275

    def test_joint_confidence_range(self):
        score = calculate_joint_confidence(0.5, 0.5)
        assert 0.0 <= score <= 1.0

    def test_severity_high(self):
        severity = determine_severity(0.85, "elephant_contact", "aggressive")
        assert severity == "HIGH"

    def test_severity_medium(self):
        severity = determine_severity(0.65, "elephant_contact", "calm")
        assert severity == "MEDIUM"

    def test_severity_low(self):
        severity = determine_severity(0.45, "environmental_noise", "calm")
        assert severity == "LOW"

    def test_severity_none(self):
        severity = determine_severity(0.20, "environmental_noise", "calm")
        assert severity == "NONE"


# ─────────────────────────────────────────────
# FUSION ENGINE TESTS
# ─────────────────────────────────────────────

class TestFusionEngine:

    def test_real_threat_detected(self):
        result = fuse(make_fence("elephant_contact", 0.89), make_acoustic("aggressive", 0.92))
        assert result.threat_status == "REAL_THREAT"
        assert result.severity_level == "HIGH"
        assert result.joint_confidence > 0.60

    def test_false_alarm_detected(self):
        result = fuse(make_fence("environmental_noise", 0.30), make_acoustic("calm", 0.25))
        assert result.threat_status == "FALSE_ALARM"
        assert result.severity_level == "NONE"

    def test_uncertain_only_fence(self):
        result = fuse(make_fence("elephant_contact", 0.75), make_acoustic("calm", 0.20))
        assert result.threat_status == "UNCERTAIN"

    def test_result_has_timestamp(self):
        result = fuse(make_fence(), make_acoustic())
        assert result.timestamp is not None

    def test_result_has_sensor_id(self):
        result = fuse(make_fence(sensor_id="node_005"), make_acoustic(sensor_id="node_005"))
        assert result.sensor_id == "node_005"

    def test_low_confidence_not_real_threat(self):
        result = fuse(make_fence("elephant_contact", 0.30), make_acoustic("aggressive", 0.30))
        assert result.threat_status != "REAL_THREAT"


# ─────────────────────────────────────────────
# TIME WINDOW TESTS
# ─────────────────────────────────────────────

class TestTimeWindow:

    def test_within_time_window(self):
        ts1 = "2026-04-26T10:30:00"
        ts2 = "2026-04-26T10:30:05"
        assert is_within_time_window(ts1, ts2) == True

    def test_outside_time_window(self):
        ts1 = "2026-04-26T10:30:00"
        ts2 = "2026-04-26T10:31:00"
        assert is_within_time_window(ts1, ts2) == False

    def test_exact_boundary(self):
        ts1 = "2026-04-26T10:30:00"
        ts2 = "2026-04-26T10:30:10"
        assert is_within_time_window(ts1, ts2) == True


# ─────────────────────────────────────────────
# ALERT MANAGER TESTS
# ─────────────────────────────────────────────

class TestAlertManager:

    def setup_method(self):
        """Clear alert buffer before each test."""
        recent_alerts.clear()

    def test_first_alert_not_duplicate(self):
        assert is_duplicate("node_001", "REAL_THREAT") == False

    def test_registered_alert_is_duplicate(self):
        register_alert("node_001", "REAL_THREAT")
        assert is_duplicate("node_001", "REAL_THREAT") == True

    def test_different_sensor_not_duplicate(self):
        register_alert("node_001", "REAL_THREAT")
        assert is_duplicate("node_002", "REAL_THREAT") == False

    def test_different_status_not_duplicate(self):
        register_alert("node_001", "REAL_THREAT")
        assert is_duplicate("node_001", "FALSE_ALARM") == False