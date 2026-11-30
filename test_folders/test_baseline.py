
from core.baseline import create_baseline, load_baseline

# Change this to a folder you want to monitor.
folder_to_monitor = "test_folder"

baseline_location = "data/baseline.json"

# Create baseline
result = create_baseline(
    folder_to_monitor,
    baseline_location
)

print("BASELINE CREATION SUCCESSFUL!")
print("--------------------------------")
print("Total files:", result["total_files"])
print("Failed files:", len(result["failed_files"]))
print("Saved to:", result["baseline_path"])

# Load and display baseline
baseline = load_baseline(baseline_location)

print("\nSAVED FILES:")

for filename, file_hash in baseline["files"].items():
    print(filename, ":", file_hash)
