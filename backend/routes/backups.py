import logging

from flask import Blueprint, jsonify, request

from backend.extensions import db
from backend.models.config_backup import ConfigBackup
from backend.models.device import Device
from backend.services.backup_service import BackupService
from backend.services.diff_service import diff_backups

logger = logging.getLogger(__name__)

backups_bp = Blueprint("backups", __name__)


@backups_bp.route("/api/devices/<int:device_id>/backups", methods=["GET"])
def list_backups(device_id):
    device = db.session.get(Device, device_id)
    if not device:
        return jsonify({"error": "not_found", "message": "Device not found"}), 404

    backups = (
        ConfigBackup.query.filter_by(device_id=device_id)
        .order_by(ConfigBackup.created_at.desc())
        .all()
    )
    return jsonify([backup.to_list_dict() for backup in backups])


@backups_bp.route(
    "/api/devices/<int:device_id>/backups/<int:backup_id>", methods=["GET"]
)
def get_backup(device_id, backup_id):
    backup = ConfigBackup.query.filter_by(
        id=backup_id, device_id=device_id
    ).first()
    if not backup:
        return jsonify({"error": "not_found", "message": "Backup not found"}), 404
    return jsonify(backup.to_detail_dict())


@backups_bp.route("/api/devices/<int:device_id>/backup", methods=["POST"])
def create_backup(device_id):
    device = db.session.get(Device, device_id)
    if not device:
        return jsonify({"error": "not_found", "message": "Device not found"}), 404

    try:
        backup = BackupService().backup_device(device)
        return jsonify({"success": True, "backup": backup.to_list_dict()}), 201
    except Exception as exc:
        logger.exception("Manual backup failed for device %s", device_id)
        return (
            jsonify(
                {
                    "success": False,
                    "error_type": "backup_failed",
                    "message": str(exc),
                }
            ),
            502,
        )


@backups_bp.route(
    "/api/devices/<int:device_id>/backups/<int:backup_id>/diff", methods=["GET"]
)
def diff_backup(device_id, backup_id):
    compare_to = request.args.get("compare_to", type=int)
    if not compare_to:
        return (
            jsonify(
                {
                    "error": "validation_error",
                    "message": "compare_to query parameter is required",
                }
            ),
            400,
        )

    backup_a = ConfigBackup.query.filter_by(
        id=backup_id, device_id=device_id
    ).first()
    backup_b = ConfigBackup.query.filter_by(
        id=compare_to, device_id=device_id
    ).first()

    if not backup_a or not backup_b:
        return jsonify({"error": "not_found", "message": "Backup not found"}), 404

    result = diff_backups(
        backup_a.raw_config,
        backup_b.raw_config,
        backup_a.id,
        backup_b.id,
    )
    return jsonify(result)
