import json
import csv

def export_to_json(messages, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(messages, f, ensure_ascii=False, indent=2)

def export_to_csv(messages, path):
    fieldnames = ["ts", "role", "text"]
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for m in messages:
            w.writerow({k: m.get(k, "") for k in fieldnames})
