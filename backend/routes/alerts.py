import logging

from flask import Blueprint, jsonify, request

from backend.extensions import db
from backend.models.alert import Alert
from backend.models.device import Device

logger = logging.getLogger(__name__)

alerts_bp = Blueprint("alerts", __name__)


@alerts_bp.route("/api/alerts", methods=["GET"])
def list_alerts():
    query = Alert.query

    severity = request.args.get("severity")
    if severity:
        query = query.filter(Alert.severity == severity)

    resolved = request.args.get("resolved")
    if resolved is not None:
        is_resolved = resolved.lower() in ("true", "1", "yes")
        query = query.filter(Alert.resolved == is_resolved)

    alerts = query.order_by(Alert.created_at.desc()).all()

    device_names = {
        d.id: d.name for d in Device.query.filter(Device.id.in_({a.device_id for a in alerts})).all()
    } if alerts else {}

    return jsonify(
        [alert.to_dict(device_name=device_names.get(alert.device_id)) for alert in alerts]
    )


@alerts_bp.route("/api/alerts/<int:alert_id>/resolve", methods=["PUT"])
def resolve_alert(alert_id):
    alert = db.session.get(Alert, alert_id)
    if not alert:
        return jsonify({"error": "not_found", "message": "Alert not found"}), 404

    alert.resolved = True
    db.session.commit()
    return jsonify(alert.to_dict())
