import json
import os
from datetime import datetime


class Counter:
    def __init__(self, file_path="data.json"):
        self.file_path = file_path
        self.counted_ids = set()
        self.class_counts = {}

        # 1. Try to LOAD previous data
        self.load_data()

    def load_data(self):
        """Loads the total counts from the JSON file if it exists."""
        if os.path.exists(self.file_path):
            try:
                with open(self.file_path, "r") as f:
                    data = json.load(f)
                    self.class_counts = data.get("totals", {})
                    print(f"✅ Loaded previous counts: {self.class_counts}")
            except Exception as e:
                print(f"⚠️ Error loading data: {e}")
                self.class_counts = {}
        else:
            print("🆕 No previous data found. Starting fresh.")

    def save_data(self):
        """Saves current counts to the JSON file."""
        try:
            data = {
                "totals": self.class_counts,
                "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            with open(self.file_path, "w") as f:
                json.dump(data, f, indent=4)
        except Exception as e:
            print(f"⚠️ Error saving data: {e}")

    def update(self, tracked_objects):
        # Flag to check if we need to save to disk this frame
        counts_changed = False

        for obj in tracked_objects:
            obj_id = obj["id"]
            label = obj["label"]

            # This Logic PREVENTS re-counting the same ID *in this session*
            if obj_id not in self.counted_ids:
                self.counted_ids.add(obj_id)

                # Increment the total count
                self.class_counts[label] = self.class_counts.get(label, 0) + 1

                print(f"💾 Counted {label} (Total: {self.class_counts[label]})")
                counts_changed = True

        # Only write to file if something changed (Saves hard drive usage)
        if counts_changed:
            self.save_data()

        return self.class_counts