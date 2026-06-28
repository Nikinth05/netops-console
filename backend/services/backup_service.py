import logging

from backend.config import Config
from backend.extensions import db
from backend.models.config_backup import ConfigBackup
from backend.models.device import Device
from backend.networking.network_service import NetworkService
from backend.services.alert_service import AlertService
from backend.services.diff_service import diff_backups

logger = logging.getLogger(__name__)


class BackupService:
    def backup_device(self, device):
        """Pull running-config and store a snapshot; alert on significant drift."""
        network = NetworkService(
            host=device.ip_address,
            username=Config.DEVICE_USERNAME,
            password=Config.DEVICE_PASSWORD,
            port=Config.DEVICE_PORT,
            vendor=device.vendor,
        )

        try:
            network.connect()
            raw_config = network.run_command("show running-config")

            previous = (
                ConfigBackup.query.filter_by(device_id=device.id)
                .order_by(ConfigBackup.created_at.desc())
                .first()
            )

            backup = ConfigBackup(device_id=device.id, raw_config=raw_config)
            db.session.add(backup)
            db.session.commit()

            if previous:
                diff_result = diff_backups(
                    previous.raw_config,
                    raw_config,
                    previous.id,
                    backup.id,
                )
                if diff_result["high_significance_changes"]:
                    AlertService().create_alert(
                        device_id=device.id,
                        alert_type="config_change_detected",
                        severity="warning",
                        message=(
                            f"High-significance config changes detected on {device.name} "
                            f"({len(diff_result['high_significance_changes'])} lines)"
                        ),
                    )

            return backup
        finally:
            network.disconnect()

    def backup_all_active(self):
        """Back up every active device — failures are isolated per device."""
        devices = Device.query.filter_by(status="active").all()
        if not devices:
            logger.info("No active devices to back up")
            return

        for device in devices:
            try:
                self.backup_device(device)
                logger.info("Backed up device %s (%s)", device.name, device.ip_address)
            except Exception:
                logger.exception(
                    "Backup failed for device %s (%s)",
                    device.name,
                    device.ip_address,
                )
