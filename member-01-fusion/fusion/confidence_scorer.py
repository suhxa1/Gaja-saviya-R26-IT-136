def calculate_joint_confidence(fence_score: float, acoustic_score: float) -> float:
    """
    Combine confidence scores from fence and acoustic sensors.
    Uses weighted average - fence signal is slightly more reliable.
    """
    fence_weight = 0.5
    acoustic_weight = 0.5

    joint = (fence_score * fence_weight) + (acoustic_score * acoustic_weight)
    return round(joint, 4)


def determine_severity(joint_confidence: float, fence_label: str, acoustic_label: str) -> str:
    """
    Determine severity level based on confidence and labels.
    """
    is_elephant_fence = fence_label == "elephant_contact"
    is_aggressive = acoustic_label == "aggressive"

    if joint_confidence >= 0.75 and is_elephant_fence and is_aggressive:
        return "HIGH"
    elif joint_confidence >= 0.60 and (is_elephant_fence or is_aggressive):
        return "MEDIUM"
    elif joint_confidence >= 0.40:
        return "LOW"
    else:
        return "NONE"