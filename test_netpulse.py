"""
Automated unit tests for NetPulse Toolkit.
"""

import unittest
import socket
from unittest.mock import patch, MagicMock
import netpulse


class TestNetPulse(unittest.TestCase):

    def test_version(self):
        self.assertEqual(netpulse.VERSION, "0.1.0")

    @patch("netpulse.socket.gethostbyname")
    def test_dns_success(self, mock_dns):
        mock_dns.return_value = "8.8.8.8"

        result = netpulse.check_dns("example.com")

        self.assertEqual(result["status"], "Success")
        self.assertEqual(result["ip"], "8.8.8.8")

    @patch("netpulse.socket.gethostbyname")
    def test_dns_failure(self, mock_dns):
        mock_dns.side_effect = socket.gaierror()

        result = netpulse.check_dns("invalid.test")

        self.assertEqual(result["status"], "Failed")

    @patch("netpulse.socket.create_connection")
    def test_internet_success(self, mock_connection):
        self.assertEqual(
            netpulse.check_internet(), "Connected"
        )

    @patch("netpulse.socket.create_connection")
    def test_internet_failure(self, mock_connection):
        mock_connection.side_effect = OSError()

        self.assertEqual(
            netpulse.check_internet(), "Connection failed"
        )

    @patch("netpulse.subprocess.run")
    def test_ping_success(self, mock_run):
        mock_run.return_value = MagicMock(
            returncode=0,
            stdout="Ping successful"
        )

        result = netpulse.ping_host("127.0.0.1")

        self.assertTrue(result["reachable"])

    @patch("netpulse.subprocess.run")
    def test_ping_failure(self, mock_run):
        mock_run.return_value = MagicMock(
            returncode=1,
            stdout="Request timed out"
        )

        result = netpulse.ping_host("127.0.0.1")

        self.assertFalse(result["reachable"])

    @patch("netpulse.socket.socket")
    def test_local_ip(self, mock_socket):
        connection = mock_socket.return_value
        connection.__enter__.return_value.getsockname.return_value = (
            "192.168.1.100", 12345
        )

        self.assertEqual(
            netpulse.get_local_ip(), "192.168.1.100"
        )


if __name__ == "__main__":
    unittest.main()
