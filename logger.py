import csv
import os
from datetime import datetime

class CSVLogger:
    def __init__(self, log_file="data/logs.csv"):
        self.log_file = log_file
        self.ensure_log_file()
    
    def ensure_log_file(self):
        """Create log file with headers if it doesn't exist"""
        if not os.path.exists(self.log_file):
            os.makedirs(os.path.dirname(self.log_file), exist_ok=True)
            with open(self.log_file, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['timestamp', 'url', 'status', 'latency_ms', 'unstable'])
    
    def log(self, url, status, latency, unstable=False):
        """Log a monitoring event to CSV"""
        timestamp = datetime.now().isoformat()
        with open(self.log_file, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([timestamp, url, status, latency, unstable])
