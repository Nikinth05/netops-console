import logging
import socket

import paramiko
from netmiko import ConnectHandler
from netmiko.exceptions import (
    NetmikoAuthenticationException,
    NetmikoTimeoutException,
)

logger = logging.getLogger(__name__)

# Netmiko supports many vendors (Arista, Juniper, etc.) even though our
# parsers currently target Cisco IOS-XE output formats.

# Auto-accept unknown SSH host keys — fine for lab/sandbox, not for untrusted production hosts.
_original_ssh_init = paramiko.SSHClient.__init__


def _ssh_init_with_auto_add(self, *args, **kwargs):
    _original_ssh_init(self, *args, **kwargs)
    self.set_missing_host_key_policy(paramiko.AutoAddPolicy())


paramiko.SSHClient.__init__ = _ssh_init_with_auto_add

VENDOR_DEVICE_TYPES = {
    "cisco": "cisco_ios",
    "arista": "arista_eos",
    "juniper": "juniper_junos",
}


class NetworkService:
    TIMEOUT = 10

    def __init__(
        self,
        host,
        username,
        password,
        port=22,
        vendor="cisco",
    ):
        self.host = host
        self.username = username
        self.password = password
        self.port = port
        self.vendor = vendor
        self._connection = None

    def _device_params(self):
        vendor_key = (self.vendor or "cisco").lower()
        return {
            "device_type": VENDOR_DEVICE_TYPES.get(vendor_key, "cisco_ios"),
            "host": self.host,
            "username": self.username,
            "password": self.password,
            "port": self.port,
            "conn_timeout": self.TIMEOUT,
            "timeout": self.TIMEOUT,
            "auth_timeout": self.TIMEOUT,
            "banner_timeout": self.TIMEOUT,
        }

    def connect(self):
        self._connection = ConnectHandler(**self._device_params())
        return self._connection

    def run_command(self, command):
        if not self._connection:
            raise RuntimeError("Not connected — call connect() first")
        return self._connection.send_command(command)

    def disconnect(self):
        if self._connection:
            self._connection.disconnect()
            self._connection = None

    @staticmethod
    def classify_error(exc):
        """Map Netmiko/SSH exceptions to API-friendly error types."""
        if isinstance(exc, NetmikoAuthenticationException):
            return {
                "error_type": "authentication_failure",
                "message": "SSH authentication failed — check username and password",
            }
        if isinstance(exc, NetmikoTimeoutException):
            return {
                "error_type": "connection_timeout",
                "message": f"Connection timed out after {NetworkService.TIMEOUT} seconds",
            }
        if isinstance(exc, (socket.timeout, TimeoutError)):
            return {
                "error_type": "connection_timeout",
                "message": "Connection timed out waiting for the device",
            }
        if isinstance(exc, (socket.gaierror, ConnectionRefusedError, OSError)):
            return {
                "error_type": "unreachable_host",
                "message": f"Cannot reach host: {exc}",
            }
        return {
            "error_type": "ssh_error",
            "message": str(exc),
        }
