from dataclasses import dataclass
from typing import Optional

@dataclass
class SensorInput:
    """Input received from Member 02 (Acoustic) or Member 03 (Fence)"""
    component: str          # "acoustic" or "fence"
    timestamp: str          # "2025-04-26T10:30:00"
    confidence_score: float # 0.0 to 1.0
    label: str              # "aggressive", "calm", "elephant_contact", "environmental_noise"
    sensor_id: str          # "node_001"

@dataclass
class FusionResult:
    """Output from the Fusion Engine"""
    timestamp: str
    threat_status: str        # "REAL_THREAT", "FALSE_ALARM", "UNCERTAIN"
    severity_level: str       # "HIGH", "MEDIUM", "LOW", "NONE"
    joint_confidence: float   # 0.0 to 1.0
    fence_label: str
    acoustic_label: str
    sensor_id: str
    message: str