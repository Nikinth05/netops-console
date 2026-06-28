from flask import Blueprint, jsonify

from backend.extensions import db
from backend.models.device import Device
from backend.models.device_metric import DeviceMetric

metrics_bp = Blueprint("metrics", __name__)


@metrics_bp.route("/api/devices/<int:device_id>/metrics", methods=["GET"])
def get_device_metrics(device_id):
    device = db.session.get(Device, device_id)
    if not device:
        return jsonify({"error": "not_found", "message": "Device not found"}), 404

    metrics = (
        DeviceMetric.query.filter_by(device_id=device_id)
        .order_by(DeviceMetric.collected_at.desc())
        .limit(20)
        .all()
    )
    return jsonify([metric.to_dict() for metric in metrics])
