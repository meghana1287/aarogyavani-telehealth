import os
import time

db_path = "telehealth.db"
if os.path.exists(db_path):
    print(f"Removing {db_path}...")
    try:
        os.remove(db_path)
        print("Removed successfully.")
    except Exception as e:
        print(f"Failed to remove: {e}")
else:
    print("No db found.")
