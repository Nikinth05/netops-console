from datetime import datetime, timezone

from backend.extensions import db


class Alert(db.Model):
    __tablename__ = "alerts"

    id = db.Column(db.Integer, primary_key=True)
    device_id = db.Column(
        db.Integer, db.ForeignKey("devices.id", ondelete="CASCADE"), nullable=False
    )
    alert_type = db.Column(db.String(64), nullable=False)
    severity = db.Column(db.String(16), nullable=False)
    message = db.Column(db.String(512), nullable=False)
    created_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )
    resolved = db.Column(db.Boolean, nullable=False, default=False)

    def to_dict(self, device_name=None):
        data = {
            "id": self.id,
            "device_id": self.device_id,
            "alert_type": self.alert_type,
            "severity": self.severity,
            "message": self.message,
            "created_at": self.created_at.isoformat(),
            "resolved": self.resolved,
        }
        if device_name is not None:
            data["device_name"] = device_name
        return data
