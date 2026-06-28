import logging

from flask import Blueprint, jsonify
from sqlalchemy import text

from backend.extensions import db

logger = logging.getLogger(__name__)

health_bp = Blueprint("health", __name__)


@health_bp.route("/api/health", methods=["GET"])
def health_check():
    try:
        db.session.execute(text("SELECT 1"))
        return jsonify({"status": "ok", "database": "connected"}), 200
    except Exception as exc:
        logger.exception("Health check failed")
        return (
            jsonify(
                {
                    "status": "error",
                    "database": "disconnected",
                    "message": str(exc),
                }
            ),
            503,
        )
