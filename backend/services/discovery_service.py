import logging
from datetime import datetime, timezone

from backend.config import Config
from backend.extensions import db
from backend.models.device import Device
from backend.models.topology_link import TopologyLink
from backend.models.topology_node import TopologyNode
from backend.networking.network_service import NetworkService
from backend.networking.topology_parsers import (
    parse_cdp_neighbors_detail,
    parse_lldp_neighbors_detail,
)

logger = logging.getLogger(__name__)


class DiscoveryService:
    def discover_device(self, device, network=None):
        """Run CDP/LLDP discovery and upsert topology nodes and links."""
        owns_connection = network is None
        if owns_connection:
            network = NetworkService(
                host=device.ip_address,
                username=Config.DEVICE_USERNAME,
                password=Config.DEVICE_PASSWORD,
                port=Config.DEVICE_PORT,
                vendor=device.vendor,
            )

        raw_output = {"cdp": None, "lldp": None}
        neighbors = []

        try:
            if owns_connection:
                network.connect()

            raw_output["cdp"] = self._run_optional_command(
                network, "show cdp neighbors detail"
            )
            if raw_output["cdp"]:
                neighbors.extend(parse_cdp_neighbors_detail(raw_output["cdp"]))

            raw_output["lldp"] = self._run_optional_command(
                network, "show lldp neighbors detail"
            )
            if raw_output["lldp"]:
                neighbors.extend(parse_lldp_neighbors_detail(raw_output["lldp"]))

            source_node = self._ensure_managed_node(device)
            links_created = 0

            for neighbor in self._dedupe_neighbors(neighbors):
                target_node = self._upsert_neighbor_node(neighbor)
                if self._upsert_link(source_node, target_node, neighbor):
                    links_created += 1

            db.session.commit()

            return {
                "success": True,
                "neighbors_found": len(neighbors),
                "links_created": links_created,
                "raw_output": raw_output,
            }
        finally:
            if owns_connection:
                network.disconnect()

    def discover_all_active(self):
        devices = Device.query.filter_by(status="active").all()
        for device in devices:
            try:
                self.discover_device(device)
                logger.info("Discovered topology for %s", device.name)
            except Exception:
                logger.exception("Discovery failed for %s", device.name)

    @staticmethod
    def _run_optional_command(network, command):
        try:
            return network.run_command(command)
        except Exception as exc:
            logger.warning("Command '%s' failed: %s", command, exc)
            return None

    @staticmethod
    def _now():
        return datetime.now(timezone.utc).replace(tzinfo=None)

    def _ensure_managed_node(self, device):
        node = TopologyNode.query.filter_by(device_id=device.id).first()
        now = self._now()

        if not node:
            node = TopologyNode(
                device_id=device.id,
                label=device.hostname,
                ip_address=device.ip_address,
                node_type="managed",
                last_seen=now,
            )
            db.session.add(node)
        else:
            node.label = device.hostname
            node.ip_address = device.ip_address
            node.node_type = "managed"
            node.last_seen = now

        db.session.flush()
        return node

    def _upsert_neighbor_node(self, neighbor):
        now = self._now()
        hostname = neighbor["hostname"]
        ip_address = neighbor.get("ip_address")

        inventory_device = None
        if ip_address:
            inventory_device = Device.query.filter_by(ip_address=ip_address).first()
        if not inventory_device:
            inventory_device = Device.query.filter_by(hostname=hostname).first()

        if inventory_device:
            return self._ensure_managed_node(inventory_device)

        node = None
        if ip_address:
            node = TopologyNode.query.filter_by(
                ip_address=ip_address, node_type="discovered"
            ).first()
        if not node:
            node = TopologyNode.query.filter_by(
                label=hostname, node_type="discovered"
            ).first()

        if not node:
            node = TopologyNode(
                label=hostname,
                ip_address=ip_address,
                platform=neighbor.get("platform"),
                node_type="discovered",
                last_seen=now,
            )
            db.session.add(node)
        else:
            node.label = hostname
            node.ip_address = ip_address or node.ip_address
            node.platform = neighbor.get("platform") or node.platform
            node.last_seen = now

        db.session.flush()
        return node

    def _upsert_link(self, source_node, target_node, neighbor):
        if source_node.id == target_node.id:
            return False

        now = self._now()
        local_if = neighbor.get("local_interface")
        remote_if = neighbor.get("remote_interface")

        link = TopologyLink.query.filter_by(
            source_node_id=source_node.id,
            target_node_id=target_node.id,
            local_interface=local_if,
        ).first()

        if not link:
            link = TopologyLink(
                source_node_id=source_node.id,
                target_node_id=target_node.id,
                local_interface=local_if,
                remote_interface=remote_if,
                last_seen=now,
            )
            db.session.add(link)
            return True

        link.remote_interface = remote_if
        link.last_seen = now
        return False

    @staticmethod
    def _dedupe_neighbors(neighbors):
        seen = set()
        unique = []
        for n in neighbors:
            key = (
                n.get("hostname"),
                n.get("local_interface"),
                n.get("remote_interface"),
                n.get("source"),
            )
            if key not in seen:
                seen.add(key)
                unique.append(n)
        return unique
