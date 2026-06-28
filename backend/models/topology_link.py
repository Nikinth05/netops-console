from datetime import datetime, timezone

from backend.extensions import db


class TopologyLink(db.Model):
    __tablename__ = "topology_links"

    id = db.Column(db.Integer, primary_key=True)
    source_node_id = db.Column(
        db.Integer, db.ForeignKey("topology_nodes.id", ondelete="CASCADE"), nullable=False
    )
    target_node_id = db.Column(
        db.Integer, db.ForeignKey("topology_nodes.id", ondelete="CASCADE"), nullable=False
    )
    local_interface = db.Column(db.String(64))
    remote_interface = db.Column(db.String(64))
    last_seen = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    def to_dict(self):
        return {
            "id": self.id,
            "source": self.source_node_id,
            "target": self.target_node_id,
            "local_interface": self.local_interface,
            "remote_interface": self.remote_interface,
            "last_seen": self.last_seen.isoformat(),
        }
