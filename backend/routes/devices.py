import logging

from flask import Blueprint, jsonify, request

from backend.extensions import db
from backend.models.device import Device
from backend.services.polling_service import PollingService

logger = logging.getLogger(__name__)

devices_bp = Blueprint("devices", __name__)

REQUIRED_FIELDS = ("name", "hostname", "ip_address", "device_type")


@devices_bp.route("/api/devices", methods=["GET"])
def list_devices():
    devices = Device.query.order_by(Device.created_at.desc()).all()
    return jsonify([device.to_dict() for device in devices])


@devices_bp.route("/api/devices", methods=["POST"])
def create_device():
    body = request.get_json(silent=True) or {}

    missing = [field for field in REQUIRED_FIELDS if not body.get(field)]
    if missing:
        return (
            jsonify(
                {
                    "error": "validation_error",
                    "message": f"Missing required fields: {', '.join(missing)}",
                }
            ),
            400,
        )

    device = Device(
        name=body["name"],
        hostname=body["hostname"],
        ip_address=body["ip_address"],
        vendor=body.get("vendor", "cisco"),
        device_type=body["device_type"],
        location=body.get("location"),
        status=body.get("status", "active"),
    )

    db.session.add(device)
    db.session.commit()
    return jsonify(device.to_dict()), 201


@devices_bp.route("/api/devices/<int:device_id>", methods=["GET"])
def get_device(device_id):
    device = db.session.get(Device, device_id)
    if not device:
        return jsonify({"error": "not_found", "message": "Device not found"}), 404
    return jsonify(device.to_dict())


@devices_bp.route("/api/devices/<int:device_id>", methods=["PUT"])
def update_device(device_id):
    device = db.session.get(Device, device_id)
    if not device:
        return jsonify({"error": "not_found", "message": "Device not found"}), 404

    body = request.get_json(silent=True) or {}
    for field in (
        "name",
        "hostname",
        "ip_address",
        "vendor",
        "device_type",
        "location",
        "status",
    ):
        if field in body:
            setattr(device, field, body[field])

    db.session.commit()
    return jsonify(device.to_dict())


@devices_bp.route("/api/devices/<int:device_id>", methods=["DELETE"])
def delete_device(device_id):
    device = db.session.get(Device, device_id)
    if not device:
        return jsonify({"error": "not_found", "message": "Device not found"}), 404

    db.session.delete(device)
    db.session.commit()
    return jsonify({"message": "Device deleted"})


@devices_bp.route("/api/devices/<int:device_id>/poll", methods=["POST"])
def poll_device(device_id):
    device = db.session.get(Device, device_id)
    if not device:
        return jsonify({"error": "not_found", "message": "Device not found"}), 404

    try:
        metric = PollingService().poll_device(device)
        return jsonify({"success": True, "metric": metric.to_dict()})
    except Exception as exc:
        logger.exception("Manual poll failed for device %s", device_id)
        return (
            jsonify(
                {
                    "success": False,
                    "error_type": "poll_failed",
                    "message": str(exc),
                }
            ),
            502,
        )
