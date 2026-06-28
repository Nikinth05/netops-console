from datetime import datetime, timedelta

from flask import Blueprint, jsonify

from backend.extensions import db
from backend.models.alert import Alert
from backend.models.device import Device
from backend.models.device_metric import DeviceMetric

dashboard_bp = Blueprint("dashboard", __name__)

ONLINE_WINDOW_MINUTES = 10


@dashboard_bp.route("/api/dashboard/summary", methods=["GET"])
def dashboard_summary():
    total_devices = Device.query.count()
    cutoff = datetime.utcnow() - timedelta(minutes=ONLINE_WINDOW_MINUTES)

    recently_polled_ids = (
        db.session.query(DeviceMetric.device_id)
        .filter(DeviceMetric.collected_at >= cutoff)
        .distinct()
        .subquery()
    )

    online_devices = (
        Device.query.filter(
            Device.status == "active",
            Device.id.in_(db.session.query(recently_polled_ids)),
        ).count()
    )

    offline_devices = total_devices - online_devices
    unresolved_alerts = Alert.query.filter_by(resolved=False).count()

    recent = (
        Alert.query.filter_by(resolved=False)
        .order_by(Alert.created_at.desc())
        .limit(5)
        .all()
    )

    return jsonify(
        {
            "total_devices": total_devices,
            "online_devices": online_devices,
            "offline_devices": offline_devices,
            "unresolved_alerts": unresolved_alerts,
            "recent_alerts": [
                {
                    "id": a.id,
                    "device_id": a.device_id,
                    "alert_type": a.alert_type,
                    "severity": a.severity,
                    "message": a.message,
                    "created_at": a.created_at.isoformat(),
                }
                for a in recent
            ],
        }
    )
