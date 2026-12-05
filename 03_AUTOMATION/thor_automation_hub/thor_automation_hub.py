
from pathlib import Path
import subprocess
import sys


# ==============================================
# THOR AUTOMATION HUB v1.0
# ==============================================

PROJECT_DIR = Path(__file__).resolve().parent
AUTOMATION_DIR = PROJECT_DIR.parent


# ==============================================
# REGISTERED PROJECTS
# ==============================================

PROJECTS = {
    "1": {
        "name": "Smart File Organizer",
        "folder": "thor_smart_file_organizer",
        "script": "thor_file_organizer_v11.py"
    },
    "2": {
        "name": "Duplicate File Finder",
        "folder": "thor_duplicate_file_finder",
        "script": "thor_duplicate_finder.py"
    },
    "3": {
        "name": "System Monitor",
        "folder": "thor_system_monitor",
        "script": "thor_system_monitor.py"
    },
    "4": {
        "name": "Network Monitor",
        "folder": "thor_network_monitor",
        "script": "thor_network_monitor.py"
    }
}


# ==============================================
# DISPLAY PROJECT STATUS
# ==============================================

def show_project_status():

    print("\nREGISTERED AUTOMATION PROJECTS")
    print("-" * 52)

    for number, project in PROJECTS.items():

        script_path = (
            AUTOMATION_DIR
            / project["folder"]
            / project["script"]
        )

        status = "READY" if script_path.is_file() else "MISSING"

        print(
            f"{number}. {project['name']:<25} [{status}]"
        )

    print("-" * 52)


# ==============================================
# LAUNCH SELECTED PROJECT
# ==============================================

def launch_project(choice):

    project = PROJECTS[choice]

    script_path = (
        AUTOMATION_DIR
        / project["folder"]
        / project["script"]
    )

    if not script_path.is_file():

        print("\nTHOR: Project script not found.")
        print(f"Expected location: {script_path}")
        return

    print("\n" + "=" * 52)
    print(f"Launching: {project['name']}")
    print("=" * 52)

    try:

        result = subprocess.run(
            [sys.executable, str(script_path)],
            cwd=str(script_path.parent),
            check=False
        )

        if result.returncode == 0:
            print("\nTHOR: Project closed successfully.")
        else:
            print(
                f"\nTHOR: Project exited with code "
                f"{result.returncode}."
            )

    except OSError as error:

        print(f"\nTHOR: Unable to launch project: {error}")

    input("\nPress Enter to return to THOR Automation Hub...")


# ==============================================
# MAIN DASHBOARD
# ==============================================

def main():

    while True:

        print("\n")
        print("=" * 52)
        print("              THOR AI LAB")
        print("            AUTOMATION HUB")
        print("                  v1.0")
        print("=" * 52)

        show_project_status()

        print("""
LAUNCH MENU

1. Smart File Organizer
2. Duplicate File Finder
3. System Monitor
4. Network Monitor

5. Refresh Project Status
6. Exit
""")

        choice = input("Choose an option: ").strip()

        if choice in PROJECTS:

            launch_project(choice)

        elif choice == "5":

            print("\nRefreshing project status...")
            show_project_status()
            input("\nPress Enter to continue...")

        elif choice == "6":

            print("\nTHOR: Automation Hub shutting down.")
            print("Goodbye boss!")
            break

        else:

            print("\nInvalid option. Please try again.")


# ==============================================
# START HUB
# ==============================================

if __name__ == "__main__":

    try:
        main()

    except KeyboardInterrupt:
        print("\nTHOR: Automation Hub stopped safely.")
