# File Integrity Monitoring System (FIMS)

A Python + Streamlit cybersecurity project that monitors files and folders using SHA-256 hashes and stores baseline data and scan events in SQLite.

## Features

- Generate SHA-256 hashes for files (chunked reading for larger files).
- Establish or reset a baseline for a selected folder.
- Detect modified, deleted, and newly added files.
- Display scan summaries, baseline records, and event history.
- Export the latest scan results as CSV.
- SQLite persistence across application restarts.
- Recursive folder scanning, with common development folders excluded.

## Technology stack

- Python 3.10+
- Streamlit
- SQLite (Python standard library)
- SHA-256 (`hashlib`)
- Pandas

## Project structure

```text
File-Integrity-Monitoring-System/
├── main.py
├── hash_generator.py
├── file_monitor.py
├── database.py
├── alert_system.py
├── requirements.txt
├── README.md
├── sample_files/
│   └── readme_sample.txt
└── tests/
    └── test_fim.py
```

## Installation

1. Install Python 3.10 or newer.
2. Download or clone this repository.
3. Open a terminal in the project directory.
4. Create and activate a virtual environment:

### Windows

```powershell
py -m venv .venv
.venv\Scripts\activate
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

5. Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run the application

```bash
streamlit run main.py
```

Streamlit normally opens the dashboard in your browser. If it does not, open the local URL printed in the terminal (usually `http://localhost:8501`).

## How to use

1. In the sidebar, enter the absolute path of the folder to monitor.
2. Keep **Include subfolders** selected if nested folders should be monitored.
3. Click **Create / reset baseline** to store the current file hashes as the trusted baseline.
4. Change, add, or delete a test file in that folder.
5. Click **Scan now**.
6. Review the status:
   - `Unchanged`: current SHA-256 matches the stored hash.
   - `Modified`: current SHA-256 differs from the stored hash.
   - `Deleted`: a previously monitored file is missing.
   - `New file`: a file exists that was not in the baseline.
7. Download the latest scan report as CSV if needed.

The first **Scan now** on a folder also creates baseline records for files not already stored. For a deliberate trusted reset, use **Create / reset baseline**.

## Run tests

From the project root:

```bash
python -m unittest discover -s tests -v
```

The tests verify a known SHA-256 digest, baseline creation, unchanged-file detection, modified-file detection, and new/deleted-file detection.

## Expected test output

All four tests should pass, similar to:

```text
test_baseline_then_unchanged ... ok
test_modified_file ... ok
test_new_and_deleted_files ... ok
test_sha256_known_content ... ok

Ran 4 tests
OK
```

## Example dashboard result

| File | Status |
|---|---|
| report.txt | Unchanged |
| config.txt | Modified |
| old_notes.txt | Deleted |
| new_notes.txt | New file |

## GitHub upload

```bash
git init
git add .
git commit -m "Initial commit: File Integrity Monitoring System"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/File-Integrity-Monitoring-System.git
git push -u origin main
```

Create an empty GitHub repository first, then replace `YOUR-USERNAME` with your GitHub username.

## Important security limitations

- SHA-256 detects content changes; it does not identify who made the change.
- The SQLite database is the local baseline. An attacker with write access to both the monitored folder and database could modify both.
- For stronger real-world protection, keep signed or backed-up baselines on a separate trusted machine or remote server, restrict database permissions, and authenticate access to the dashboard.
- A scan is a point-in-time check, not continuous real-time monitoring.
- The tool skips symbolic links and common development folders to reduce traversal surprises.
- Only monitor folders you own or are authorized to inspect.

## Future enhancements

- Email notifications for detected changes.
- Scheduled scans.
- User login and role-based access.
- Remote or signed baseline storage.
- Real-time monitoring using a filesystem event library.
- PDF report generation.
