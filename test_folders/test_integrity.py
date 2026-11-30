
from core.integrity_checker import check_integrity

folder_to_monitor = "test_folder"
baseline_location = "data/baseline.json"

try:

    report = check_integrity(
        folder_to_monitor,
        baseline_location
    )

    print("\nFILE INTEGRITY SCAN REPORT")
    print("=" * 40)

    for item in report["results"]:

        print(
            f'{item["file"]:<25} | {item["status"]}'
        )

    print("=" * 40)

    print("Files scanned:", report["total_files"])
    print("Errors:", len(report["errors"]))

    for filename in report["errors"]:
        print("Could not read:", filename)

except (ValueError, FileNotFoundError, OSError) as error:
    print("Scan failed:", error)

