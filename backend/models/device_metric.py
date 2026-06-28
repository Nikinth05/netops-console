from datetime import datetime, timezone

from backend.extensions import db


class DeviceMetric(db.Model):
    __tablename__ = "device_metrics"

    id = db.Column(db.Integer, primary_key=True)
    device_id = db.Column(
        db.Integer, db.ForeignKey("devices.id", ondelete="CASCADE"), nullable=False
    )
    cpu_percent = db.Column(db.Float)
    memory_percent = db.Column(db.Float)
    interface_status = db.Column(db.JSON)
    collected_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    def to_dict(self):
        return {
            "id": self.id,
            "device_id": self.device_id,
            "cpu_percent": self.cpu_percent,
            "memory_percent": self.memory_percent,
            "interface_status": self.interface_status,
            "collected_at": self.collected_at.isoformat(),
        }
