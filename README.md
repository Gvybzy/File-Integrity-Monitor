# File Integrity Monitor (FIM)

A Python-based File Integrity Monitoring application that detects unauthorized file changes using SHA-256 hashing and HMAC authentication.

## Overview

File Integrity Monitor (FIM) is a desktop application designed to help users monitor the integrity of files within a selected directory. It establishes a trusted baseline of existing files and compares their current state against that baseline to identify possible modifications, additions, and deletions.

The application features a graphical user interface built with Python's Tkinter library, making file integrity monitoring accessible through a simple dashboard.

## Features

- **SHA-256 File Hashing** – Generates unique cryptographic hashes to identify file content changes.
- **Baseline Management** – Creates and stores a reference baseline of monitored files.
- **HMAC Authentication** – Uses HMAC-SHA256 to verify baseline authenticity and detect unauthorized baseline modifications.
- **File Change Detection** – Identifies modified, added, deleted, and unchanged files.
- **Background Scanning** – Performs integrity scans in a background thread to keep the interface responsive.
- **Security Alerts** – Displays warnings when file changes are detected.
- **Activity Logging** – Records important application activities and scan results.
- **GUI Dashboard** – Provides a user-friendly interface with file status summaries.

## Technologies Used

- Python
- Tkinter
- SHA-256 (Hashlib)
- HMAC Authentication
- JSON
- Threading
- Logging

## Project Structure

```text
FileIntegrityMonitor/
│
├── core/
│   ├── __init__.py
│   ├── hasher.py
│   ├── baseline.py
│   ├── integrity_checker.py
│   └── logger.py
│
├── data/
├── logs/
├── test_folders/
│
├── main.py
├── requirements.txt
├── README.md
├── LICENSE
└── .gitignore
```

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/FileIntegrityMonitor.git
```

### 2. Navigate to the Project Directory

```bash
cd FileIntegrityMonitor
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate the Virtual Environment

**Windows CMD:**

```cmd
.venv\Scripts\activate
```

### 5. Run the Application

```bash
python main.py
```

No external Python packages are currently required. The application uses Python's standard library.

## How to Use

1. Launch the application.
2. Select the folder you want to monitor.
3. Click **Create Baseline** to establish the trusted file reference.
4. Click **Scan Files** to check the selected folder.
5. Review the dashboard and detected file changes.
6. Check the application logs for recorded activities.

## File Status Indicators

| Status | Description |
|---|---|
| UNCHANGED | File content matches the baseline. |
| MODIFIED | Existing file content has changed. |
| ADDED | A new file has been detected. |
| DELETED | A previously monitored file is missing. |
| ERROR | The application could not read a file. |

## Security Notes

- Baseline files are authenticated using HMAC-SHA256.
- The secret key is stored outside the project directory in the user's application data folder.
- The baseline cannot be authenticated if its original security key is missing or invalid.
- Keep the secret key protected. Anyone who obtains it may be able to forge a valid baseline.
- Do not upload personal baseline files, secret keys, or application logs to public repositories.

## Limitations

- File integrity checks are initiated manually by the user.
- The application does not currently provide continuous real-time filesystem monitoring.
- HMAC authentication protects the baseline only while the secret key remains secure.
- Files that cannot be accessed are reported as errors.

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

## Author

Developed as a Python cybersecurity project focused on file integrity monitoring, cryptographic hashing, and baseline authentication.
