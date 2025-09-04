import datetime

LOG_FILE = "logs/interactions.log"

def log_interaction(role, content):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        timestamp = datetime.datetime.now().isoformat()
        f.write(f"[{timestamp}] {role}: {content}\n")