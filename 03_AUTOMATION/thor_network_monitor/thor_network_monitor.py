
import time
import socket
from pathlib import Path
from datetime import datetime
import psutil


# ==============================================
# THOR NETWORK MONITOR v1.0
# ==============================================

PROJECT_DIR = Path(__file__).resolve().parent
REPORT_DIR = PROJECT_DIR / "reports"


# ==============================================
# FORMAT DATA
# ==============================================

def format_bytes(value):

    if value < 1024:
        return f"{value} B"

    if value < 1024 ** 2:
        return f"{value / 1024:.2f} KB"

    if value < 1024 ** 3:
        return f"{value / (1024 ** 2):.2f} MB"

    return f"{value / (1024 ** 3):.2f} GB"


def format_speed(value):

    return f"{format_bytes(value)}/s"


# ==============================================
# NETWORK SPEED MONITOR
# ==============================================

def get_network_speed():

    before = psutil.net_io_counters()

    time.sleep(1)

    after = psutil.net_io_counters()

    download = max(0, after.bytes_recv - before.bytes_recv)
    upload = max(0, after.bytes_sent - before.bytes_sent)

    return {
        "download": download,
        "upload": upload
    }


# ==============================================
# TOTAL DATA USAGE
# ==============================================

def get_network_usage():

    counters = psutil.net_io_counters()

    return {
        "sent": counters.bytes_sent,
        "received": counters.bytes_recv,
        "packets_sent": counters.packets_sent,
        "packets_received": counters.packets_recv,
        "errors_in": counters.errin,
        "errors_out": counters.errout,
        "drops_in": counters.dropin,
        "drops_out": counters.dropout
    }


# ==============================================
# NETWORK INTERFACES
# ==============================================

def get_network_interfaces():

    interfaces = psutil.net_if_stats()
    results = []

    for name, stats in sorted(interfaces.items()):

        results.append({
            "name": name,
            "status": "UP" if stats.isup else "DOWN",
            "speed": stats.speed,
            "mtu": stats.mtu
        })

    return results


# ==============================================
# INTERNET CONNECTIVITY CHECK
# ==============================================

def check_internet():

    start = time.perf_counter()

    try:

        connection = socket.create_connection(
            ("example.com", 443),
            timeout=3
        )

        connection.close()

        latency = (time.perf_counter() - start) * 1000

        return {
            "connected": True,
            "latency": latency
        }

    except OSError:

        return {
            "connected": False,
            "latency": None
        }


# ==============================================
# ACTIVE CONNECTION SUMMARY
# ==============================================

def get_connection_summary():

    try:

        connections = psutil.net_connections(kind="inet")

        summary = {
            "total": len(connections),
            "established": 0,
            "listening": 0,
            "other": 0,
            "available": True
        }

        for connection in connections:

            if connection.status == psutil.CONN_ESTABLISHED:
                summary["established"] += 1

            elif connection.status == psutil.CONN_LISTEN:
                summary["listening"] += 1

            else:
                summary["other"] += 1

        return summary

    except (psutil.AccessDenied, OSError):

        return {
            "total": 0,
            "established": 0,
            "listening": 0,
            "other": 0,
            "available": False
        }


# ==============================================
# NETWORK OVERVIEW
# ==============================================

def show_network_overview():

    print("\nCollecting network information...")

    usage = get_network_usage()
    speed = get_network_speed()
    internet = check_internet()
    interfaces = get_network_interfaces()

    print("\n" + "=" * 48)
    print("          THOR NETWORK MONITOR")
    print("=" * 48)

    print("\nINTERNET CONNECTIVITY")
    print("-" * 48)

    if internet["connected"]:

        print("Internet Status: CONNECTED")
        print(f"Connection Check: {internet['latency']:.2f} ms")

    else:

        print("Internet Status: UNAVAILABLE")
        print("Connection check failed or timed out.")

    print("\nNETWORK SPEED")
    print("-" * 48)

    print(f"Download: {format_speed(speed['download'])}")
    print(f"Upload: {format_speed(speed['upload'])}")

    print("\nTOTAL DATA USAGE")
    print("-" * 48)

    print(f"Data Received: {format_bytes(usage['received'])}")
    print(f"Data Sent: {format_bytes(usage['sent'])}")

    print("\nNETWORK INTERFACES")
    print("-" * 48)

    for interface in interfaces:

        print(
            f"{interface['name']} | "
            f"Status: {interface['status']} | "
            f"Speed: {interface['speed']} Mbps"
        )

    print("\nNETWORK ERRORS")
    print("-" * 48)

    print(f"Incoming Errors: {usage['errors_in']}")
    print(f"Outgoing Errors: {usage['errors_out']}")
    print(f"Incoming Drops: {usage['drops_in']}")
    print(f"Outgoing Drops: {usage['drops_out']}")

    print("\nTHOR: Network overview completed.")


# ==============================================
# LIVE SPEED TEST
# ==============================================

def show_network_speed():

    print("\nMeasuring network traffic for 1 second...")

    speed = get_network_speed()

    print("\nTHOR NETWORK SPEED")
    print("-" * 48)

    print(f"Download Speed: {format_speed(speed['download'])}")
    print(f"Upload Speed: {format_speed(speed['upload'])}")

    print("\nMeasurement completed.")


# ==============================================
# DISPLAY NETWORK INTERFACES
# ==============================================

def show_interfaces():

    interfaces = get_network_interfaces()

    print("\nTHOR NETWORK INTERFACES")
    print("-" * 48)

    if not interfaces:

        print("No network interfaces found.")
        return

    for number, interface in enumerate(interfaces, start=1):

        print(f"\n{number}. {interface['name']}")
        print(f"   Status: {interface['status']}")
        print(f"   Speed: {interface['speed']} Mbps")
        print(f"   MTU: {interface['mtu']}")


# ==============================================
# CONNECTION SUMMARY
# ==============================================

def show_connections():

    print("\nTHOR CONNECTION MONITOR")
    print("-" * 48)

    summary = get_connection_summary()

    if not summary["available"]:

        print("Connection details unavailable.")
        print("Windows may require elevated permissions.")
        return

    print(f"Total Connections: {summary['total']}")
    print(f"Established: {summary['established']}")
    print(f"Listening: {summary['listening']}")
    print(f"Other States: {summary['other']}")


# ==============================================
# GENERATE NETWORK REPORT
# ==============================================

def generate_report():

    print("\nGenerating network report...")

    usage = get_network_usage()
    speed = get_network_speed()
    internet = check_internet()
    interfaces = get_network_interfaces()
    connections = get_connection_summary()

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    report_path = REPORT_DIR / (
        f"network_report_{timestamp}.txt"
    )

    details = [
        "THOR NETWORK MONITOR v1.0",
        "=" * 48,
        f"Date: {datetime.now().isoformat(timespec='seconds')}",
        "",
        "INTERNET CONNECTIVITY",
        f"Connected: {internet['connected']}",
        f"Connection Check: {internet['latency'] if internet['latency'] is not None else 'Unavailable'} ms",
        "",
        "NETWORK SPEED",
        f"Download: {format_speed(speed['download'])}",
        f"Upload: {format_speed(speed['upload'])}",
        "",
        "TOTAL DATA USAGE",
        f"Received: {format_bytes(usage['received'])}",
        f"Sent: {format_bytes(usage['sent'])}",
        "",
        "NETWORK ERRORS",
        f"Incoming Errors: {usage['errors_in']}",
        f"Outgoing Errors: {usage['errors_out']}",
        f"Incoming Drops: {usage['drops_in']}",
        f"Outgoing Drops: {usage['drops_out']}",
        "",
        "NETWORK INTERFACES"
    ]

    for interface in interfaces:

        details.append(
            f"{interface['name']} | "
            f"{interface['status']} | "
            f"{interface['speed']} Mbps"
        )

    details.extend([
        "",
        "CONNECTION SUMMARY",
        f"Available: {connections['available']}",
        f"Total: {connections['total']}",
        f"Established: {connections['established']}",
        f"Listening: {connections['listening']}",
        f"Other: {connections['other']}"
    ])

    report_path.write_text(
        "\n".join(details),
        encoding="utf-8"
    )

    print(f"\nReport saved: {report_path.name}")


# ==============================================
# MAIN MENU
# ==============================================

def main():

    while True:

        print("\n" + "=" * 48)
        print("          THOR NETWORK MONITOR")
        print("                  v1.0")
        print("=" * 48)

        print("""
1. View Network Overview
2. Check Network Speed
3. View Network Interfaces
4. View Active Connections
5. Generate Network Report
6. Exit
""")

        choice = input("Choose an option: ").strip()

        if choice == "1":

            show_network_overview()

        elif choice == "2":

            show_network_speed()

        elif choice == "3":

            show_interfaces()

        elif choice == "4":

            show_connections()

        elif choice == "5":

            generate_report()

        elif choice == "6":

            print("\nTHOR: Network monitoring stopped. Goodbye boss!")
            break

        else:

            print("Invalid option. Try again.")


# ==============================================
# START PROGRAM
# ==============================================

if __name__ == "__main__":

    try:
        main()

    except KeyboardInterrupt:
        print("\nTHOR: Monitoring interrupted safely.")
