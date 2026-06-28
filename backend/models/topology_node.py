from datetime import datetime, timezone

from backend.extensions import db


class TopologyNode(db.Model):
    __tablename__ = "topology_nodes"

    id = db.Column(db.Integer, primary_key=True)
    device_id = db.Column(
        db.Integer, db.ForeignKey("devices.id", ondelete="SET NULL"), nullable=True
    )
    label = db.Column(db.String(128), nullable=False)
    ip_address = db.Column(db.String(45))
    platform = db.Column(db.String(128))
    node_type = db.Column(db.String(32), nullable=False, default="discovered")
    last_seen = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    outgoing_links = db.relationship(
        "TopologyLink",
        foreign_keys="TopologyLink.source_node_id",
        backref="source_node",
        lazy=True,
        cascade="all, delete-orphan",
    )
    incoming_links = db.relationship(
        "TopologyLink",
        foreign_keys="TopologyLink.target_node_id",
        backref="target_node",
        lazy=True,
    )

    def to_dict(self):
        return {
            "id": self.id,
            "device_id": self.device_id,
            "label": self.label,
            "ip_address": self.ip_address,
            "platform": self.platform,
            "node_type": self.node_type,
            "last_seen": self.last_seen.isoformat(),
        }
