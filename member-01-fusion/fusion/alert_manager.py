from datetime import datetime, timedelta

# Store recent alerts in memory (acts as short-term buffer)
recent_alerts = []
BUFFER_MINUTES = 5  # Don't repeat same alert within 5 minutes


def is_duplicate(sensor_id: str, threat_status: str) -> bool:
    """Check if this alert was already sent recently."""
    now = datetime.now()
    for alert in recent_alerts:
        time_diff = now - alert["time"]
        if (alert["sensor_id"] == sensor_id and
                alert["threat_status"] == threat_status and
                time_diff < timedelta(minutes=BUFFER_MINUTES)):
            return True
    return False


def register_alert(sensor_id: str, threat_status: str):
    """Register a new alert in the buffer."""
    recent_alerts.append({
        "sensor_id": sensor_id,
        "threat_status": threat_status,
        "time": datetime.now()
    })

    # Keep buffer clean - remove old alerts
    cutoff = datetime.now() - timedelta(minutes=BUFFER_MINUTES)
    recent_alerts[:] = [a for a in recent_alerts if a["time"] > cutoff]