import json
from datetime import datetime

SCAN_HISTORY_FILE = "scan_history.json"

# Function to load the previous scan history
def load_scan_history():
    try:
        with open(SCAN_HISTORY_FILE, "r") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

# Function to save new scan result to the history
def save_scan_result(scan_result):
    scan_history = load_scan_history()

    # Add new result with timestamp
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    scan_result["timestamp"] = timestamp
    scan_history.append(scan_result)

    # Save updated scan history to the file
    with open(SCAN_HISTORY_FILE, "w") as file:
        json.dump(scan_history, file, indent=4)

# Example of how you can use this in your code
def save_current_scan(findings):
    scan_result = {
        "findings": findings,
        "total_forms_scanned": len(findings)
    }
    save_scan_result(scan_result)
    print(f"Scan results saved to {SCAN_HISTORY_FILE}")

