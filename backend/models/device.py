from datetime import datetime, timezone

from backend.extensions import db


class Device(db.Model):
    __tablename__ = "devices"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), nullable=False)
    hostname = db.Column(db.String(128), nullable=False)
    ip_address = db.Column(db.String(45), nullable=False, unique=True)
    vendor = db.Column(db.String(64), nullable=False, default="cisco")
    device_type = db.Column(db.String(32), nullable=False)
    location = db.Column(db.String(128))
    status = db.Column(db.String(32), nullable=False, default="active")
    created_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    metrics = db.relationship(
        "DeviceMetric", backref="device", lazy=True, cascade="all, delete-orphan"
    )
    backups = db.relationship(
        "ConfigBackup", backref="device", lazy=True, cascade="all, delete-orphan"
    )
    alerts = db.relationship(
        "Alert", backref="device", lazy=True, cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "hostname": self.hostname,
            "ip_address": self.ip_address,
            "vendor": self.vendor,
            "device_type": self.device_type,
            "location": self.location,
            "status": self.status,
            "created_at": self.created_at.isoformat(),
        }
