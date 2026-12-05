
from pathlib import Path
from datetime import datetime
import json
import shutil


# --------------------------------------------------
# THOR SMART FILE ORGANIZER v1.1
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent
SOURCE_DIR = PROJECT_DIR / "test_files"
OUTPUT_DIR = SOURCE_DIR / "Organized"
REPORT_DIR = PROJECT_DIR / "reports"
UNDO_FILE = REPORT_DIR / "last_run.json"


# File categories and supported extensions
FILE_CATEGORIES = {
    "Images": {
        ".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp"
    },
    "Documents": {
        ".pdf", ".doc", ".docx", ".txt", ".rtf",
        ".ppt", ".pptx", ".xls", ".xlsx", ".csv"
    },
    "Videos": {
        ".mp4", ".mkv", ".mov", ".avi", ".wmv"
    },
    "Audio": {
        ".mp3", ".wav", ".aac", ".flac", ".m4a"
    },
    "Archives": {
        ".zip", ".rar", ".7z", ".tar", ".gz"
    },
    "Code": {
        ".py", ".js", ".html", ".css", ".java",
        ".cpp", ".c", ".json", ".xml", ".sql"
    }
}


# --------------------------------------------------
# CATEGORY DETECTION
# --------------------------------------------------

def get_category(file_path):
    extension = file_path.suffix.lower()

    for category, extensions in FILE_CATEGORIES.items():
        if extension in extensions:
            return category

    return "Other"


# --------------------------------------------------
# PREVENT FILE OVERWRITING
# --------------------------------------------------

def unique_destination(destination):
    original = destination
    counter = 1

    while destination.exists():
        destination = (
            original.parent /
            f"{original.stem}_{counter}{original.suffix}"
        )
        counter += 1

    return destination


# --------------------------------------------------
# SAVE UNDO HISTORY
# --------------------------------------------------

def save_undo(records):
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    temp_file = UNDO_FILE.with_suffix(".tmp")

    temp_file.write_text(
        json.dumps(records, indent=4),
        encoding="utf-8"
    )

    temp_file.replace(UNDO_FILE)


# --------------------------------------------------
# GENERATE REPORT
# --------------------------------------------------

def write_report(title, details):
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

    report_file = REPORT_DIR / f"report_{timestamp}.txt"

    content = [
        "THOR SMART FILE ORGANIZER v1.1",
        title,
        f"Date: {datetime.now().isoformat(timespec='seconds')}",
        "-" * 45,
        *details
    ]

    report_file.write_text(
        "\n".join(content),
        encoding="utf-8"
    )

    print(f"\nReport saved: {report_file.name}")


# --------------------------------------------------
# ORGANIZE FILES
# --------------------------------------------------

def organize_files():

    if not SOURCE_DIR.is_dir():
        print("Test files folder not found.")
        return

    # Only process files directly inside test_files.
    # Already organized files are excluded.
    files = [
        item for item in SOURCE_DIR.iterdir()
        if item.is_file() and item.name != ".gitkeep"
    ]

    if not files:
        print("\nNo new files to organise.")
        return

    plan = []
    reserved = set()

    # Prepare organization plan
    for file in files:

        category = get_category(file)

        destination = OUTPUT_DIR / category / file.name
        destination = unique_destination(destination)

        while str(destination).casefold() in reserved:
            destination = unique_destination(
                destination.parent /
                f"{destination.stem}_copy{destination.suffix}"
            )

        reserved.add(str(destination).casefold())

        plan.append((file, destination, category))

    # Preview
    print("\nORGANISATION PREVIEW")
    print("-" * 45)

    for source, destination, category in plan:
        print(f"{source.name} -> {category}")

    print(f"\nTotal files: {len(plan)}")

    confirmation = input(
        "\nType MOVE to confirm: "
    ).strip()

    if confirmation != "MOVE":
        print("Cancelled. No files moved.")
        return

    records = []
    moved = 0
    failed = 0

    # Move files
    for source, destination, category in plan:

        try:
            destination.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            # Check again before moving
            destination = unique_destination(destination)

            shutil.move(
                str(source),
                str(destination)
            )

            records.append({
                "source": str(source),
                "destination": str(destination),
                "category": category
            })

            moved += 1

            print(f"MOVED: {source.name}")

        except OSError as error:
            failed += 1
            print(f"FAILED: {source.name} - {error}")

    # Save undo history only once
    if records:

        try:
            previous = []

            if UNDO_FILE.exists():

                try:
                    previous = json.loads(
                        UNDO_FILE.read_text(encoding="utf-8")
                    )

                    if not isinstance(previous, list):
                        previous = []

                except (OSError, json.JSONDecodeError):
                    previous = []

            # Preserve older undo records
            save_undo(previous + records)

        except OSError as error:
            print(
                "WARNING: Undo record could not be saved:",
                error
            )

    # Generate report
    report_details = [
        f"Moved: {moved}",
        f"Failed: {failed}"
    ]

    for source, destination, category in plan:
        report_details.append(
            f"{source.name} -> {category}"
        )

    write_report(
        "FILE ORGANISATION",
        report_details
    )

    print(f"\nSuccessfully moved: {moved}")
    print(f"Failed: {failed}")


# --------------------------------------------------
# FOLDER SUMMARY
# --------------------------------------------------

def folder_summary():

    print("\nTHOR FOLDER SUMMARY")
    print("-" * 45)

    if not OUTPUT_DIR.is_dir():
        print("No organised folders found.")
        return

    total = 0
    details = []

    for folder in sorted(OUTPUT_DIR.iterdir()):

        if folder.is_dir():

            count = sum(
                1
                for item in folder.rglob("*")
                if item.is_file()
            )

            total += count

            details.append(
                f"{folder.name}: {count} files"
            )

            print(
                f"{folder.name}: {count} files"
            )

    print("-" * 45)
    print(f"TOTAL FILES: {total}")

    if details:
        write_report(
            "FOLDER SUMMARY",
            details
        )


# --------------------------------------------------
# UNDO ORGANIZATION
# --------------------------------------------------

def undo_last_run():

    if not UNDO_FILE.exists():

        print("\nNo saved undo history found.")
        print(
            "Older v1.0 moves cannot be undone automatically."
        )
        return

    try:
        records = json.loads(
            UNDO_FILE.read_text(encoding="utf-8")
        )

        if not isinstance(records, list):
            print("Undo history format is invalid.")
            return

    except (OSError, json.JSONDecodeError):

        print("Undo history could not be read.")
        return

    if not records:
        print("Nothing to undo.")
        return

    print(f"\nFiles in undo history: {len(records)}")
    print(
        "Only files from recorded Thor operations will be restored."
    )

    confirmation = input(
        "\nType UNDO to confirm: "
    ).strip()

    if confirmation != "UNDO":
        print("Undo cancelled.")
        return

    remaining = []
    restored = 0
    details = []

    # Restore files in reverse order
    for record in reversed(records):

        try:
            source = Path(record["source"])
            destination = Path(record["destination"])

            if not destination.exists():
                remaining.append(record)
                continue

            # Safety check: file must be inside Organized
            if not destination.resolve().is_relative_to(
                OUTPUT_DIR.resolve()
            ):
                remaining.append(record)

                print(
                    "Skipped unsafe destination:",
                    destination
                )

                continue

            # Never overwrite an existing source file
            restore_path = unique_destination(source)

            restore_path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            shutil.move(
                str(destination),
                str(restore_path)
            )

            restored += 1

            details.append(
                f"Restored: {restore_path.name}"
            )

            print(
                f"RESTORED: {restore_path.name}"
            )

        except (OSError, ValueError, KeyError, TypeError) as error:

            remaining.append(record)

            print(
                f"Could not restore a file: {error}"
            )

    # Update undo history
    remaining = list(reversed(remaining))

    try:
        if remaining:
            save_undo(remaining)
        elif UNDO_FILE.exists():
            UNDO_FILE.unlink()

    except OSError as error:
        print("WARNING: Undo history could not be updated:", error)

    # Generate undo report
    write_report(
        "UNDO OPERATION",
        details
    )

    print(f"\nFiles restored: {restored}")
    print(f"Files still pending: {len(remaining)}")


# --------------------------------------------------
# MAIN MENU
# --------------------------------------------------

def main():

    while True:

        print("\n" + "=" * 45)
        print("       THOR SMART FILE ORGANIZER")
        print("                  v1.1")
        print("=" * 45)

        print("""
1. Organize files
2. View folder summary
3. Undo recorded organization
4. Exit
""")

        choice = input(
            "Choose an option: "
        ).strip()

        if choice == "1":

            organize_files()

        elif choice == "2":

            folder_summary()

        elif choice == "3":

            undo_last_run()

        elif choice == "4":

            print("THOR: Goodbye boss!")
            break

        else:

            print("Invalid option. Try again.")


# --------------------------------------------------
# START PROGRAM
# --------------------------------------------------

if __name__ == "__main__":
    main()
