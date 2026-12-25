"""
NetPulse - Network Diagnostics Toolkit
Version: 0.1.0
Author: Brandon Alberhasky
License: MIT
"""

import socket
import subprocess
import platform
import json
from datetime import datetime

VERSION = "0.1.0"


def get_local_ip():
    """Identify the local IP address."""
    try:
        with socket.socket(
            socket.AF_INET, socket.SOCK_DGRAM
        ) as sock:
            sock.connect(("1.1.1.1", 80))
            return sock.getsockname()[0]
    except OSError:
        return "Unavailable"


def check_dns(host="google.com"):
    """Test DNS resolution."""
    try:
        return {
            "host": host,
            "ip": socket.gethostbyname(host),
            "status": "Success"
        }
    except OSError:
        return {
            "host": host,
            "status": "Failed"
        }


def ping_host(host="1.1.1.1"):
    """Test connectivity, latency and packet loss."""
    flag = "-n" if platform.system() == "Windows" else "-c"

    try:
        result = subprocess.run(
            ["ping", flag, "4", host],
            capture_output=True,
            text=True,
            errors="replace",
            timeout=30
        )

        return {
            "host": host,
            "reachable": result.returncode == 0,
            "output": result.stdout or result.stderr
        }

    except (OSError, subprocess.TimeoutExpired) as error:
        return {
            "host": host,
            "reachable": False,
            "error": str(error)
        }


def check_internet():
    """Test external TCP connectivity."""
    try:
        with socket.create_connection(
            ("1.1.1.1", 443), timeout=5
        ):
            return "Connected"
    except OSError:
        return "Connection failed"


def run_diagnostics():
    """Run network diagnostics."""
    return {
        "version": VERSION,
        "timestamp": datetime.now().isoformat(),
        "operating_system": platform.system(),
        "local_ip": get_local_ip(),
        "internet": check_internet(),
        "dns": check_dns(),
        "ping": ping_host()
    }


def save_report(report):
    """Export diagnostics to a JSON file."""
    filename = datetime.now().strftime(
        "netpulse_%Y%m%d_%H%M%S.json"
    )

    with open(filename, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print(f"\nReport saved: {filename}")


def main():
    print("=" * 45)
    print(f"NetPulse Network Toolkit v{VERSION}")
    print("=" * 45)

    while True:
        print("\n1. Run full network diagnostics")
        print("2. Ping a device")
        print("3. Test DNS resolution")
        print("4. Show local IP address")
        print("5. Exit")

        choice = input("\nSelect an option: ").strip()

        if choice == "1":
            report = run_diagnostics()
            print(json.dumps(report, indent=4))

            if input("\nSave report? (y/n): ").lower() == "y":
                save_report(report)

        elif choice == "2":
            host = input("Enter IP or hostname: ").strip()

            if not host or host.startswith("-"):
                print("Invalid host.")
                continue

            print(json.dumps(ping_host(host), indent=4))

        elif choice == "3":
            host = input("Enter domain: ").strip()
            print(json.dumps(check_dns(host), indent=4))

        elif choice == "4":
            print(f"Local IP: {get_local_ip()}")

        elif choice == "5":
            print("Thank you for using NetPulse!")
            break

        else:
            print("Invalid option. Try again.")


if __name__ == "__main__":
    main()
