from src.checker import check_host


def load_hosts(path):
    """Read hosts from a text file, one per line. Blank lines and # comments are skipped."""
    with open(path, encoding="utf-8") as file:
        lines = (line.split("#", 1)[0].strip() for line in file)
        return [line for line in lines if line]


def check_hosts(hosts):
    """Check every host and return the list of results."""
    return [check_host(host) for host in hosts]
