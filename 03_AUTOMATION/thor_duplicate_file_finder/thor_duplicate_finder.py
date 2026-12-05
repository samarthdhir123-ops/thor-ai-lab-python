
from pathlib import Path
from datetime import datetime
import hashlib


# ==============================================
# THOR DUPLICATE FILE FINDER v1.0
# ==============================================

PROJECT_DIR = Path(__file__).resolve().parent
SCAN_DIR = PROJECT_DIR / "test_files"
REPORT_DIR = PROJECT_DIR / "reports"

CHUNK_SIZE = 1024 * 1024


# ==============================================
# FILE HASHING - SHA256
# ==============================================

def calculate_hash(file_path):

    sha256 = hashlib.sha256()

    with file_path.open("rb") as file:

        while True:

            chunk = file.read(CHUNK_SIZE)

            if not chunk:
                break

            sha256.update(chunk)

    return sha256.hexdigest()


# ==============================================
# FORMAT FILE SIZE
# ==============================================

def format_size(size):

    if size < 1024:
        return f"{size} bytes"

    elif size < 1024 ** 2:
        return f"{size / 1024:.2f} KB"

    elif size < 1024 ** 3:
        return f"{size / (1024 ** 2):.2f} MB"

    return f"{size / (1024 ** 3):.2f} GB"


# ==============================================
# GENERATE REPORT
# ==============================================

def generate_report(details):

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    report_path = REPORT_DIR / (
        f"duplicate_report_{timestamp}.txt"
    )

    report_path.write_text(
        "\n".join(details),
        encoding="utf-8"
    )

    print(f"\nReport saved: {report_path.name}")


# ==============================================
# DUPLICATE SCANNER
# ==============================================

def scan_for_duplicates():

    if not SCAN_DIR.is_dir():

        print("Test files folder not found.")
        return

    print("\nTHOR DUPLICATE SCANNER")
    print("-" * 45)

    # Discover files safely
    files = [
        item
        for item in SCAN_DIR.rglob("*")
        if item.is_file()
        and not item.is_symlink()
        and item.name != ".gitkeep"
    ]

    if not files:

        print("No files found.")
        return

    print(f"Files discovered: {len(files)}")

    # Step 1: Group files by size
    size_groups = {}

    for file_path in files:

        try:
            size = file_path.stat().st_size

            size_groups.setdefault(
                size, []
            ).append(file_path)

        except OSError as error:

            print(f"Cannot access {file_path.name}: {error}")

    # Step 2: Hash only files sharing a size
    hash_groups = {}
    errors = []

    hashed_count = 0

    for size, same_size_files in size_groups.items():

        if len(same_size_files) < 2:
            continue

        for file_path in same_size_files:

            try:

                file_hash = calculate_hash(file_path)

                hash_groups.setdefault(
                    (size, file_hash), []
                ).append(file_path)

                hashed_count += 1

            except OSError as error:

                errors.append(
                    f"{file_path}: {error}"
                )

    # Step 3: Identify duplicate groups
    duplicate_groups = [
        (size, file_hash, paths)
        for (size, file_hash), paths
        in hash_groups.items()
        if len(paths) > 1
    ]

    duplicate_groups.sort(
        key=lambda item: str(item[2][0]).lower()
    )

    # Step 4: Display results
    print("\nSCAN RESULTS")
    print("-" * 45)

    print(f"Files discovered: {len(files)}")
    print(f"Files hashed: {hashed_count}")

    details = [
        "THOR DUPLICATE FILE FINDER v1.0",
        f"Scan date: {datetime.now().isoformat(timespec='seconds')}",
        "-" * 45,
        f"Files discovered: {len(files)}",
        f"Files hashed: {hashed_count}"
    ]

    total_duplicates = 0
    total_wasted = 0

    if not duplicate_groups:

        print("No duplicate files found.")
        details.append("No duplicate files found.")

    else:

        for number, (size, file_hash, paths) in enumerate(
            duplicate_groups, start=1
        ):

            duplicate_count = len(paths) - 1
            wasted_space = size * duplicate_count

            total_duplicates += duplicate_count
            total_wasted += wasted_space

            print(f"\nDUPLICATE GROUP #{number}")
            print(f"File size: {format_size(size)}")

            for path in paths:
                print(f"  {path.relative_to(PROJECT_DIR)}")

            print(
                f"Duplicate copies: {duplicate_count}"
            )

            print(
                f"Potential wasted space: {format_size(wasted_space)}"
            )

            details.extend([
                "",
                f"DUPLICATE GROUP #{number}",
                f"SHA256: {file_hash}",
                f"File size: {format_size(size)}"
            ])

            for path in paths:
                details.append(str(path))

            details.append(
                f"Duplicate copies: {duplicate_count}"
            )

            details.append(
                f"Potential wasted space: {format_size(wasted_space)}"
            )

    print("\n" + "-" * 45)
    print(f"Duplicate copies: {total_duplicates}")
    print(f"Potential wasted space: {format_size(total_wasted)}")

    details.extend([
        "",
        f"Total duplicate copies: {total_duplicates}",
        f"Potential wasted space: {format_size(total_wasted)}",
        f"Files with errors: {len(errors)}"
    ])

    if errors:
        details.extend(["", "ERRORS:"])
        details.extend(errors)

    # Save report
    generate_report(details)

    print("\nTHOR: Scan completed.")
    print("No files were modified or deleted.")


# ==============================================
# MAIN MENU
# ==============================================

def main():

    while True:

        print("\n" + "=" * 45)
        print("       THOR DUPLICATE FILE FINDER")
        print("                  v1.0")
        print("=" * 45)

        print("""
1. Scan for duplicate files
2. Exit
""")

        choice = input("Choose an option: ").strip()

        if choice == "1":

            scan_for_duplicates()

        elif choice == "2":

            print("THOR: Goodbye boss!")
            break

        else:

            print("Invalid option. Try again.")


if __name__ == "__main__":
    main()
