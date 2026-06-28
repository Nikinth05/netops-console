import logging

from backend.extensions import db
from backend.models.alert import Alert

logger = logging.getLogger(__name__)

CPU_THRESHOLD = 80
MEMORY_THRESHOLD = 80


class AlertService:
    def create_alert(self, device_id, alert_type, severity, message):
        """Skip duplicate unresolved alerts for the same device and type."""
        existing = Alert.query.filter_by(
            device_id=device_id,
            alert_type=alert_type,
            resolved=False,
        ).first()
        if existing:
            logger.info(
                "Skipping duplicate alert %s for device %s",
                alert_type,
                device_id,
            )
            return existing

        alert = Alert(
            device_id=device_id,
            alert_type=alert_type,
            severity=severity,
            message=message,
        )
        db.session.add(alert)
        db.session.commit()
        logger.info("Created alert %s for device %s", alert_type, device_id)
        return alert

    def check_metric_thresholds(self, device, metric):
        if metric.cpu_percent is not None and metric.cpu_percent > CPU_THRESHOLD:
            self.create_alert(
                device_id=device.id,
                alert_type="cpu_threshold_exceeded",
                severity="warning",
                message=f"CPU utilization {metric.cpu_percent}% exceeds {CPU_THRESHOLD}% on {device.name}",
            )

        if (
            metric.memory_percent is not None
            and metric.memory_percent > MEMORY_THRESHOLD
        ):
            self.create_alert(
                device_id=device.id,
                alert_type="memory_threshold_exceeded",
                severity="warning",
                message=(
                    f"Memory utilization {metric.memory_percent}% exceeds "
                    f"{MEMORY_THRESHOLD}% on {device.name}"
                ),
            )

    def alert_device_unreachable(self, device, error_message):
        self.create_alert(
            device_id=device.id,
            alert_type="device_unreachable",
            severity="critical",
            message=f"Device {device.name} unreachable during poll: {error_message}",
        )
