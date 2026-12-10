import csv
import platform
import re
import subprocess
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_FILE = BASE_DIR / "network_report.csv"

LATENCY_PATTERN = re.compile(r"time[=<]\s*(\d+(?:\.\d+)?)\s*ms", re.IGNORECASE)


def build_ping_command(host):
    """Return the ping command for the current OS (send 1 packet only)."""
    if platform.system().lower() == "windows":
        return ["ping", "-n", "1", "-w", "2000", host]
    return ["ping", "-c", "1", host]


def check_host(host):
    """Ping a host once and return its status and latency."""
    if not host or not host.strip():
        raise ValueError("Host cannot be empty!")

    host = host.strip()

    try:
        result = subprocess.run(
            build_ping_command(host),
            capture_output=True,
            text=True,
            timeout=5,
        )
    except (subprocess.TimeoutExpired, OSError):
        return {"host": host, "status": "DOWN", "latency_ms": None}

    if result.returncode != 0:
        return {"host": host, "status": "DOWN", "latency_ms": None}

    # some systems print part of the ping output to stderr
    output = result.stdout + result.stderr
    match = LATENCY_PATTERN.search(output)
    latency = float(match.group(1)) if match else None

    return {"host": host, "status": "UP", "latency_ms": latency}


def save_report(result):
    """Append a check result to a CSV report."""

    with REPORT_FILE.open("a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["timestamp", "host", "status", "latency_ms"],
        )
        if file.tell() == 0:
            writer.writeheader()
        writer.writerow({
            "timestamp": datetime.now().isoformat(timespec="seconds"), **result
        })


def main():
    print("=" * 40)
    print("       Network Health Checker")
    print("=" * 40)

    host = input("Enter IP address or domain: ")

    print("Checking connectivity...")
    try:
        result = check_host(host)
    except ValueError as err:
        print(f"Error: {err}")
        return

    latency = result["latency_ms"]

    print("\n--- CHECK RESULT ---")
    print(f"Host    : {result['host']}")
    print(f"Status  : {result['status']}")
    print(f"Latency : {latency} ms" if latency is not None else "Latency : N/A")

    save_report(result)
    print(f"\nReport saved to: {REPORT_FILE.name}")


if __name__ == "__main__":
    main()
