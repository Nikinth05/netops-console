import logging

from flask import Blueprint, jsonify

from backend.extensions import db
from backend.models.device import Device
from backend.models.topology_link import TopologyLink
from backend.models.topology_node import TopologyNode
from backend.services.discovery_service import DiscoveryService

logger = logging.getLogger(__name__)

topology_bp = Blueprint("topology", __name__)


@topology_bp.route("/api/topology", methods=["GET"])
def get_topology():
    nodes = TopologyNode.query.order_by(TopologyNode.label).all()
    links = TopologyLink.query.all()
    return jsonify(
        {
            "nodes": [
                {
                    "id": n.id,
                    "label": n.label,
                    "ip_address": n.ip_address,
                    "platform": n.platform,
                    "node_type": n.node_type,
                    "device_id": n.device_id,
                }
                for n in nodes
            ],
            "links": [link.to_dict() for link in links],
        }
    )


@topology_bp.route("/api/devices/<int:device_id>/discover", methods=["POST"])
def discover_device(device_id):
    device = db.session.get(Device, device_id)
    if not device:
        return jsonify({"error": "not_found", "message": "Device not found"}), 404

    try:
        result = DiscoveryService().discover_device(device)
        return jsonify(result)
    except Exception as exc:
        logger.exception("Discovery failed for device %s", device_id)
        return (
            jsonify(
                {
                    "success": False,
                    "error_type": "discovery_failed",
                    "message": str(exc),
                }
            ),
            502,
        )
