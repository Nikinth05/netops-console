import logging

from flask import Blueprint, jsonify, request

from backend.config import Config
from backend.networking.network_service import NetworkService
from backend.networking.parsers import parse_show_version

logger = logging.getLogger(__name__)

connection_bp = Blueprint("connection", __name__)


@connection_bp.route("/api/test-connection", methods=["POST"])
def test_connection():
    body = request.get_json(silent=True) or {}

    host = body.get("host") or Config.DEVICE_HOST
    username = body.get("username") or Config.DEVICE_USERNAME
    password = body.get("password") or Config.DEVICE_PASSWORD
    port = body.get("port") or Config.DEVICE_PORT

    if not all([host, username, password]):
        return (
            jsonify(
                {
                    "success": False,
                    "error_type": "missing_credentials",
                    "message": "Provide host, username, and password in the request body or .env",
                }
            ),
            400,
        )

    command = "show version"
    network = NetworkService(host=host, username=username, password=password, port=port)

    try:
        network.connect()
        raw_output = network.run_command(command)
        parsed = parse_show_version(raw_output)

        return jsonify(
            {
                "success": True,
                "host": host,
                "command": command,
                "data": parsed,
                "raw_output": raw_output,
            }
        )
    except Exception as exc:
        logger.warning("Test connection failed for %s: %s", host, exc)
        error = NetworkService.classify_error(exc)
        return jsonify({"success": False, **error}), 502
    finally:
        network.disconnect()
