import shutil
import os
from pathlib import Path
from datetime import datetime, timedelta
import psutil


# ==============================================
# THOR SYSTEM MONITOR v1.0
# ==============================================

PROJECT_DIR = Path(__file__).resolve().parent
REPORT_DIR = PROJECT_DIR / "reports"


# ==============================================
# UTILITY FUNCTIONS
# ==============================================

def format_bytes(size):

    if size < 1024:
        return f"{size} B"

    elif size < 1024 ** 2:
        return f"{size / 1024:.2f} KB"

    elif size < 1024 ** 3:
        return f"{size / (1024 ** 2):.2f} MB"

    return f"{size / (1024 ** 3):.2f} GB"


def get_status(value, warning=80, critical=90):

    if value >= critical:
        return "CRITICAL"

    elif value >= warning:
        return "WARNING"

    return "NORMAL"


# ==============================================
# DISK MONITOR
# ==============================================


def get_disk_information():

    drives = []
    candidates = [
        Path(os.environ.get("SystemDrive", "C:") + "\\"),
        Path(PROJECT_DIR.anchor)
    ]

    checked = set()

    for drive in candidates:

        drive_name = str(drive)

        if not drive_name or drive_name.lower() in checked:
            continue

        checked.add(drive_name.lower())

        try:

            # Use Python's built-in disk usage function
            usage = shutil.disk_usage(drive_name)

            percent = (
                usage.used / usage.total * 100
                if usage.total else 0
            )

            drives.append({
                "drive": drive_name,
                "total": usage.total,
                "used": usage.used,
                "free": usage.free,
                "percent": percent
            })

        except (OSError, PermissionError) as error:
            print(f"Could not access drive {drive_name}: {error}")

    return drives


# ==============================================
# PROCESS MONITOR
# ==============================================

def get_top_processes(limit=5):

    processes = []

    for process in psutil.process_iter(["pid", "name"]):

        try:

            memory = process.memory_info().rss

            processes.append({
                "pid": process.info["pid"],
                "name": process.info["name"] or "Unknown",
                "memory": memory
            })

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess
        ):
            continue

    processes.sort(
        key=lambda item: item["memory"],
        reverse=True
    )

    return processes[:limit]


# ==============================================
# SYSTEM HEALTH
# ==============================================

def get_health_status(cpu, ram, disks):

    statuses = {
        "CPU": get_status(cpu),
        "RAM": get_status(ram)
    }

    for disk in disks:

        free_percent = 100 - disk["percent"]

        if free_percent < 10:
            statuses[f"Disk {disk['drive']}"] = "CRITICAL"

        elif free_percent < 15:
            statuses[f"Disk {disk['drive']}"] = "WARNING"

        else:
            statuses[f"Disk {disk['drive']}"] = "NORMAL"

    if "CRITICAL" in statuses.values():
        overall = "CRITICAL"

    elif "WARNING" in statuses.values():
        overall = "WARNING"

    else:
        overall = "HEALTHY"

    return overall, statuses


# ==============================================
# COLLECT SYSTEM INFORMATION
# ==============================================

def collect_system_information():

    print("\nCollecting system information...")

    cpu_usage = psutil.cpu_percent(interval=1)

    memory = psutil.virtual_memory()

    disks = get_disk_information()

    processes = get_top_processes()

    boot_time = datetime.fromtimestamp(psutil.boot_time())

    uptime = datetime.now() - boot_time

    overall, statuses = get_health_status(
        cpu_usage,
        memory.percent,
        disks
    )

    return {
        "timestamp": datetime.now(),
        "cpu": cpu_usage,
        "ram_total": memory.total,
        "ram_used": memory.used,
        "ram_available": memory.available,
        "ram_percent": memory.percent,
        "disks": disks,
        "processes": processes,
        "boot_time": boot_time,
        "uptime": uptime,
        "overall": overall,
        "statuses": statuses
    }


# ==============================================
# SYSTEM OVERVIEW
# ==============================================

def show_system_overview():

    data = collect_system_information()

    print("\n" + "=" * 48)
    print("          THOR SYSTEM MONITOR")
    print("=" * 48)

    print(f"Date: {data['timestamp'].strftime('%d-%m-%Y %H:%M:%S')}")

    print("\nCPU MONITOR")
    print("-" * 48)

    print(f"CPU Usage: {data['cpu']:.1f}%")
    print(f"CPU Status: {data['statuses']['CPU']}")

    print("\nRAM MONITOR")
    print("-" * 48)

    print(f"Total RAM: {format_bytes(data['ram_total'])}")
    print(f"Used RAM: {format_bytes(data['ram_used'])}")
    print(f"Available RAM: {format_bytes(data['ram_available'])}")
    print(f"RAM Usage: {data['ram_percent']:.1f}%")
    print(f"RAM Status: {data['statuses']['RAM']}")

    print("\nDISK MONITOR")
    print("-" * 48)

    for disk in data["disks"]:

        status = data["statuses"].get(
            f"Disk {disk['drive']}", "UNKNOWN"
        )

        print(f"\nDrive: {disk['drive']}")
        print(f"Total: {format_bytes(disk['total'])}")
        print(f"Used: {format_bytes(disk['used'])}")
        print(f"Free: {format_bytes(disk['free'])}")
        print(f"Usage: {disk['percent']:.1f}%")
        print(f"Status: {status}")

    print("\nSYSTEM INFORMATION")
    print("-" * 48)

    print(f"Last Boot: {data['boot_time']}")
    print(f"System Uptime: {str(data['uptime']).split('.')[0]}")

    print("\nOVERALL SYSTEM HEALTH")
    print("-" * 48)

    print(f"THOR HEALTH STATUS: {data['overall']}")

    return data


# ==============================================
# PROCESS REPORT
# ==============================================

def show_processes():

    print("\nTHOR TOP MEMORY PROCESSES")
    print("-" * 48)

    processes = get_top_processes()

    if not processes:
        print("No process information available.")
        return

    for number, process in enumerate(processes, start=1):

        print(
            f"{number}. {process['name']} "
            f"| PID: {process['pid']} "
            f"| RAM: {format_bytes(process['memory'])}"
        )


# ==============================================
# SAVE SYSTEM REPORT
# ==============================================

def save_system_report():

    data = collect_system_information()

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    report_path = REPORT_DIR / (
        f"system_report_{timestamp}.txt"
    )

    details = [
        "THOR SYSTEM MONITOR v1.0",
        "=" * 48,
        f"Date: {data['timestamp']}",
        "",
        "CPU MONITOR",
        f"CPU Usage: {data['cpu']:.1f}%",
        f"CPU Status: {data['statuses']['CPU']}",
        "",
        "RAM MONITOR",
        f"Total RAM: {format_bytes(data['ram_total'])}",
        f"Used RAM: {format_bytes(data['ram_used'])}",
        f"Available RAM: {format_bytes(data['ram_available'])}",
        f"RAM Usage: {data['ram_percent']:.1f}%",
        f"RAM Status: {data['statuses']['RAM']}",
        "",
        "DISK MONITOR"
    ]

    for disk in data["disks"]:

        details.extend([
            "",
            f"Drive: {disk['drive']}",
            f"Total: {format_bytes(disk['total'])}",
            f"Used: {format_bytes(disk['used'])}",
            f"Free: {format_bytes(disk['free'])}",
            f"Usage: {disk['percent']:.1f}%",
            f"Status: {data['statuses'].get(f'Disk {disk['drive']}')}"
        ])

    details.extend([
        "",
        "TOP MEMORY PROCESSES"
    ])

    for process in data["processes"]:

        details.append(
            f"{process['name']} | PID: {process['pid']} "
            f"| RAM: {format_bytes(process['memory'])}"
        )

    details.extend([
        "",
        f"System Uptime: {str(data['uptime']).split('.')[0]}",
        f"Overall Health: {data['overall']}"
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
        print("          THOR SYSTEM MONITOR")
        print("                  v1.0")
        print("=" * 48)

        print("""
1. View System Overview
2. View Top Memory Processes
3. Generate System Health Report
4. Exit
""")

        choice = input("Choose an option: ").strip()

        if choice == "1":

            show_system_overview()

        elif choice == "2":

            show_processes()

        elif choice == "3":

            save_system_report()

        elif choice == "4":

            print("\nTHOR: System monitoring stopped. Goodbye boss!")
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
