"""
Cleanup script to remove unnecessary test and temporary files
"""
import os
import glob

# Files to delete
files_to_delete = [
    "test_court_parsing.py",
    "scraper.log",  # Optional: old log file
]

# Patterns to delete
patterns_to_delete = [
    "__pycache__/**",
    "**/__pycache__/**",
    "*.pyc",
]

print("="*60)
print("CLEANUP SCRIPT - Removing unnecessary files")
print("="*60)

deleted_count = 0

# Delete specific files
for filename in files_to_delete:
    if os.path.exists(filename):
        try:
            os.remove(filename)
            print(f"✓ Deleted: {filename}")
            deleted_count += 1
        except Exception as e:
            print(f"✗ Failed to delete {filename}: {e}")
    else:
        print(f"  (File not found: {filename})")

# Delete pattern matches
for pattern in patterns_to_delete:
    matches = glob.glob(pattern, recursive=True)
    for filepath in matches:
        try:
            if os.path.isfile(filepath):
                os.remove(filepath)
                print(f"✓ Deleted: {filepath}")
                deleted_count += 1
            elif os.path.isdir(filepath):
                # Remove directory if empty
                try:
                    os.rmdir(filepath)
                    print(f"✓ Removed directory: {filepath}")
                    deleted_count += 1
                except:
                    pass  # Directory not empty, skip
        except Exception as e:
            print(f"✗ Failed to delete {filepath}: {e}")

print("="*60)
print(f"Cleanup complete! {deleted_count} items removed.")
print("="*60)
