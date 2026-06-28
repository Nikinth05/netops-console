from datetime import datetime, timezone

from backend.extensions import db


class ConfigBackup(db.Model):
    __tablename__ = "config_backups"

    id = db.Column(db.Integer, primary_key=True)
    device_id = db.Column(
        db.Integer, db.ForeignKey("devices.id", ondelete="CASCADE"), nullable=False
    )
    raw_config = db.Column(db.Text, nullable=False)
    created_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    def to_list_dict(self):
        return {
            "id": self.id,
            "device_id": self.device_id,
            "created_at": self.created_at.isoformat(),
            "size": len(self.raw_config) if self.raw_config else 0,
        }

    def to_detail_dict(self):
        return {
            "id": self.id,
            "device_id": self.device_id,
            "raw_config": self.raw_config,
            "created_at": self.created_at.isoformat(),
            "size": len(self.raw_config) if self.raw_config else 0,
        }
