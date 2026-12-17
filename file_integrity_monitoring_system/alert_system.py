"""Small helper to summarize scan outcomes."""

def summarize(results):
    counts = {"Unchanged": 0, "Modified": 0, "Deleted": 0, "New file": 0}
    for result in results:
        status = result.get("Status")
        if status in counts:
            counts[status] += 1
    return counts

def has_alerts(results):
    return any(item.get("Status") in {"Modified", "Deleted", "New file"} for item in results)
