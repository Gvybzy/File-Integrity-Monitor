
from pathlib import Path

from core.hasher import calculate_file_hash
from core.baseline import load_baseline


def check_integrity(folder_path, baseline_path):
    """
    Compare current files against the saved baseline.

    Returns detected file changes and scan errors.
    """

    folder = Path(folder_path)

    if not folder.exists() or not folder.is_dir():
        raise ValueError("Selected folder does not exist.")

    baseline_data = load_baseline(baseline_path)

    # Make sure the baseline belongs to the selected folder.
    if Path(baseline_data["folder"]).resolve() != folder.resolve():
        raise ValueError("Baseline belongs to a different folder.")

    original_files = baseline_data["files"]

    current_files = {}
    errors = []

    # Scan current directory.
    for file_path in folder.rglob("*"):

        if not file_path.is_file():
            continue

        relative_path = file_path.relative_to(folder).as_posix()

        file_hash = calculate_file_hash(file_path)

        if file_hash is None:
            errors.append(relative_path)
            continue

        current_files[relative_path] = file_hash

    results = []

    # Check existing and modified files.
    for filename, original_hash in original_files.items():

        if filename not in current_files:

            # Don't report an unreadable file as deleted.
            if filename not in errors:
                results.append({
                    "file": filename,
                    "status": "DELETED"
                })

        elif current_files[filename] != original_hash:

            results.append({
                "file": filename,
                "status": "MODIFIED"
            })

        else:

            results.append({
                "file": filename,
                "status": "UNCHANGED"
            })

    # Detect newly added files.
    for filename in current_files:

        if filename not in original_files:

            results.append({
                "file": filename,
                "status": "ADDED"
            })

    return {
        "results": results,
        "errors": errors,
        "total_files": len(current_files)
    }
