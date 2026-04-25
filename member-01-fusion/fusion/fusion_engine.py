from datetime import datetime
from models.schemas import SensorInput, FusionResult
from fusion.confidence_scorer import calculate_joint_confidence, determine_severity
from fusion.alert_manager import is_duplicate, register_alert

# Time window in seconds - inputs must arrive within this window to be fused
TIME_WINDOW_SECONDS = 10


def parse_timestamp(ts: str) -> datetime:
    return datetime.fromisoformat(ts)


def is_within_time_window(ts1: str, ts2: str) -> bool:
    """Check if two inputs arrived within the acceptable time window."""
    diff = abs((parse_timestamp(ts1) - parse_timestamp(ts2)).total_seconds())
    return diff <= TIME_WINDOW_SECONDS


def determine_threat_status(joint_confidence: float, fence_label: str, acoustic_label: str) -> str:
    """Decide if this is a real threat, false alarm, or uncertain."""
    is_elephant_fence = fence_label == "elephant_contact"
    is_elephant_acoustic = acoustic_label == "aggressive"
    is_calm_acoustic = acoustic_label == "calm"

    # Both sensors agree - definite elephant threat
    if is_elephant_fence and is_elephant_acoustic and joint_confidence >= 0.60:
        return "REAL_THREAT"

    # Only one sensor triggered - uncertain
    elif is_elephant_fence and not is_elephant_acoustic:
        return "UNCERTAIN"

    # Acoustic detected elephant but fence didn't - uncertain
    elif is_elephant_acoustic and not is_elephant_fence:
        return "UNCERTAIN"

    # No elephant evidence from either sensor - false alarm
    else:
        return "FALSE_ALARM"


def fuse(fence_input: SensorInput, acoustic_input: SensorInput) -> FusionResult:
    """
    Main fusion function.
    Takes inputs from fence and acoustic sensors and returns a validated result.
    """

    # Step 1: Check time synchronization
    if not is_within_time_window(fence_input.timestamp, acoustic_input.timestamp):
        return FusionResult(
            timestamp=datetime.now().isoformat(),
            threat_status="UNCERTAIN",
            severity_level="LOW",
            joint_confidence=0.0,
            fence_label=fence_input.label,
            acoustic_label=acoustic_input.label,
            sensor_id=fence_input.sensor_id,
            message="Inputs outside time window - cannot fuse reliably."
        )

    # Step 2: Calculate joint confidence
    joint_confidence = calculate_joint_confidence(
        fence_input.confidence_score,
        acoustic_input.confidence_score
    )

    # Step 3: Determine threat status
    threat_status = determine_threat_status(
        joint_confidence,
        fence_input.label,
        acoustic_input.label
    )

    # Step 4: Determine severity
    severity = determine_severity(
        joint_confidence,
        fence_input.label,
        acoustic_input.label
    )

    # Step 5: Check for duplicates
    if is_duplicate(fence_input.sensor_id, threat_status):
        message = "Duplicate alert suppressed."
    else:
        register_alert(fence_input.sensor_id, threat_status)
        message = f"Alert validated: {threat_status} at sensor {fence_input.sensor_id}"

    # Step 6: Return final result
    return FusionResult(
        timestamp=datetime.now().isoformat(),
        threat_status=threat_status,
        severity_level=severity,
        joint_confidence=joint_confidence,
        fence_label=fence_input.label,
        acoustic_label=acoustic_input.label,
        sensor_id=fence_input.sensor_id,
        message=message
    )