import logging

from backend.config import Config
from backend.extensions import db
from backend.models.device import Device
from backend.models.device_metric import DeviceMetric
from backend.networking.network_service import NetworkService
from backend.networking.parsers import (
    parse_cpu_utilization,
    parse_interface_brief,
    parse_memory_utilization,
)
from backend.services.alert_service import AlertService
from backend.services.discovery_service import DiscoveryService

logger = logging.getLogger(__name__)


class PollingService:
    def poll_device(self, device):
        """Connect to one device, collect metrics, and persist a snapshot."""
        network = NetworkService(
            host=device.ip_address,
            username=Config.DEVICE_USERNAME,
            password=Config.DEVICE_PASSWORD,
            port=Config.DEVICE_PORT,
            vendor=device.vendor,
        )

        try:
            network.connect()

            iface_output = network.run_command("show ip interface brief")
            cpu_output = network.run_command("show processes cpu")
            version_output = network.run_command("show version")

            metric = DeviceMetric(
                device_id=device.id,
                cpu_percent=parse_cpu_utilization(cpu_output),
                memory_percent=parse_memory_utilization(version_output),
                interface_status=parse_interface_brief(iface_output),
            )
            db.session.add(metric)
            db.session.commit()

            AlertService().check_metric_thresholds(device, metric)

            try:
                DiscoveryService().discover_device(device, network=network)
            except Exception:
                logger.exception("Topology discovery failed during poll for %s", device.name)

            return metric
        except Exception as exc:
            AlertService().alert_device_unreachable(device, str(exc))
            raise
        finally:
            network.disconnect()

    def poll_all_active(self):
        """Poll every active device — failures are isolated per device."""
        devices = Device.query.filter_by(status="active").all()
        if not devices:
            logger.info("No active devices to poll")
            return

        for device in devices:
            try:
                self.poll_device(device)
                logger.info("Polled device %s (%s)", device.name, device.ip_address)
            except Exception:
                logger.exception(
                    "Polling failed for device %s (%s)",
                    device.name,
                    device.ip_address,
                )
