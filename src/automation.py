import sys

from src.checker import REPORT_FILE, check_host, save_report


def load_hosts(path):
    """Read hosts from a text file, one per line. Blank lines and # comments are skipped."""
    with open(path, encoding="utf-8") as file:
        lines = (line.split("#", 1)[0].strip() for line in file)
        return [line for line in lines if line]


def check_hosts(hosts):
    """Check every host and return the list of results."""
    return [check_host(host) for host in hosts]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print("Usage: python -m src.automation <hosts_file>")
        return 1

    try:
        hosts = load_hosts(argv[0])
    except OSError as err:
        print(f"Error: cannot read hosts file ({err})")
        return 1

    if not hosts:
        print("Error: hosts file is empty")
        return 1

    print(f"{'HOST':<30} {'STATUS':<7} LATENCY")
    for result in check_hosts(hosts):
        latency = result["latency_ms"]
        latency_text = f"{latency} ms" if latency is not None else "N/A"
        print(f"{result['host']:<30} {result['status']:<7} {latency_text}")
        save_report(result)

    print(f"\nReport saved to: {REPORT_FILE.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
