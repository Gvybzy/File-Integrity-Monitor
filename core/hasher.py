
import hashlib


def calculate_file_hash(file_path):
    """
    Generate a SHA-256 hash for a file.

    Args:
        file_path: Path to the file.

    Returns:
        SHA-256 hash as a hexadecimal string,
        or None if the file cannot be accessed.
    """

    sha256 = hashlib.sha256()

    try:
        with open(file_path, "rb") as file:

            # Read in 64 KB chunks to handle large files efficiently.
            while True:
                chunk = file.read(65536)

                if not chunk:
                    break

                sha256.update(chunk)

        return sha256.hexdigest()

    except OSError as error:
        print(f"Error hashing file: {error}")
        return None
