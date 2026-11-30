
import json
import os
import re
import hmac
import hashlib
import secrets
import tempfile

from pathlib import Path
from datetime import datetime, timezone

from core.hasher import calculate_file_hash


def get_secret_key_path():
    """
    Store the secret key outside the project directory.
    """

    app_data = Path(
        os.environ.get(
            "APPDATA",
            Path.home() / "AppData" / "Roaming"
        )
    )

    return app_data / "FileIntegrityMonitor" / "secret.key"


def get_or_create_secret_key():
    """
    Retrieve the existing secret key or generate a new one.
    """

    key_path = get_secret_key_path()
    key_path.parent.mkdir(parents=True, exist_ok=True)

    if not key_path.exists():
        key_path.write_bytes(secrets.token_bytes(32))

    secret_key = key_path.read_bytes()

    if len(secret_key) != 32:
        raise ValueError("Invalid baseline security key.")

    return secret_key


def generate_signature(baseline_data, secret_key):
    """
    Generate an HMAC-SHA256 signature for baseline data.
    """

    payload = {
        key: value
        for key, value in baseline_data.items()
        if key != "signature"
    }

    canonical_data = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False
    ).encode("utf-8")

    return hmac.new(
        secret_key,
        canonical_data,
        hashlib.sha256
    ).hexdigest()


def create_baseline(folder_path, baseline_path):
    """
    Generate and securely save a signed SHA-256 baseline.
    """

    folder = Path(folder_path)
    baseline_file = Path(baseline_path)

    if not folder.exists() or not folder.is_dir():
        raise ValueError("Selected folder does not exist.")

    baseline_file.parent.mkdir(parents=True, exist_ok=True)

    baseline_data = {
        "folder": str(folder.resolve()),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "files": {}
    }

    failed_files = []

    for file_path in folder.rglob("*"):

        if not file_path.is_file():
            continue

        relative_path = file_path.relative_to(folder).as_posix()

        file_hash = calculate_file_hash(file_path)

        if file_hash is None:
            failed_files.append(relative_path)
            continue

        baseline_data["files"][relative_path] = file_hash

    # Generate a signature using the secret key.
    secret_key = get_or_create_secret_key()

    baseline_data["signature"] = generate_signature(
        baseline_data,
        secret_key
    )

    # Save baseline using a temporary file.
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=baseline_file.parent,
            suffix=".tmp",
            delete=False
        ) as temp_file:

            temp_path = Path(temp_file.name)

            json.dump(
                baseline_data,
                temp_file,
                indent=4
            )

            temp_file.flush()
            os.fsync(temp_file.fileno())

        os.replace(temp_path, baseline_file)

    finally:
        if temp_path is not None and temp_path.exists():
            temp_path.unlink()

    return {
        "total_files": len(baseline_data["files"]),
        "failed_files": failed_files,
        "baseline_path": str(baseline_file)
    }


def load_baseline(baseline_path):
    """
    Load, validate, and authenticate a saved baseline.
    """

    baseline_file = Path(baseline_path)

    if not baseline_file.exists():
        raise FileNotFoundError("No baseline file found.")

    try:
        with open(baseline_file, "r", encoding="utf-8") as file:
            baseline_data = json.load(file)

    except json.JSONDecodeError as error:
        raise ValueError(
            "Baseline file contains invalid JSON."
        ) from error

    except UnicodeDecodeError as error:
        raise ValueError(
            "Baseline file contains invalid text encoding."
        ) from error

    if not isinstance(baseline_data, dict):
        raise ValueError("Invalid baseline format.")

    required_fields = [
        "folder",
        "created_at",
        "files",
        "signature"
    ]

    for field in required_fields:
        if field not in baseline_data:
            raise ValueError(
                f"Baseline is missing the {field} field."
            )

    if not isinstance(baseline_data["folder"], str):
        raise ValueError("Invalid folder field in baseline.")

    if not baseline_data["folder"].strip():
        raise ValueError("Baseline folder cannot be empty.")

    if not isinstance(baseline_data["created_at"], str):
        raise ValueError("Invalid created_at field in baseline.")

    try:
        datetime.fromisoformat(baseline_data["created_at"])

    except ValueError as error:
        raise ValueError(
            "Invalid timestamp in baseline."
        ) from error

    if not isinstance(baseline_data["files"], dict):
        raise ValueError("Invalid files field in baseline.")

    for filename, file_hash in baseline_data["files"].items():

        if not isinstance(filename, str) or not filename:
            raise ValueError("Invalid filename in baseline.")

        if not isinstance(file_hash, str):
            raise ValueError(
                f"Invalid SHA-256 hash for: {filename}"
            )

        if not re.fullmatch(r"[a-fA-F0-9]{64}", file_hash):
            raise ValueError(
                f"Invalid SHA-256 hash for: {filename}"
            )

    # Validate signature format.
    signature = baseline_data["signature"]

    if not isinstance(signature, str):
        raise ValueError("Invalid baseline signature.")

    if not re.fullmatch(r"[a-fA-F0-9]{64}", signature):
        raise ValueError("Invalid baseline signature.")

    # The key must already exist when loading a baseline.
    key_path = get_secret_key_path()

    if not key_path.exists():
        raise ValueError(
            "Baseline security key is missing. "
            "The baseline cannot be authenticated."
        )

    secret_key = key_path.read_bytes()

    if len(secret_key) != 32:
        raise ValueError("Invalid baseline security key.")

    # Verify the baseline signature.
    expected_signature = generate_signature(
        baseline_data,
        secret_key
    )

    if not hmac.compare_digest(signature, expected_signature):
        raise ValueError(
            "Baseline integrity verification failed! "
            "The baseline may have been modified."
        )

    return baseline_data
