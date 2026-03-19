import requests
import time
import random

API_URL = "http://localhost:8000/ingest"

def send_mock_event(event_type, payload):
    data = {
        "event_type": event_type,
        "source_service": "mock-website-v1",
        "payload": payload
    }
    try:
        response = requests.post(API_URL, json=data)
        print(f"Sent {event_type}: Status {response.status_code}")
    except Exception as e:
        print(f"Failed to connect: {e}")

# Scenario 1: Normal Traffic
def simulate_traffic():
    print("🚀 Starting Event Simulation...")
    while True:
        # Randomly send a page load or an auth failure
        if random.random() > 0.8:
            # Trigger a potential Brute Force (Security Worker logic)
            print("⚠️ Simulating failed login...")
            send_mock_event("auth_failure", {"ip": "192.168.1.50", "user": "admin"})
        else:
            send_mock_event("page_load", {"url": "/home", "duration_ms": random.randint(100, 500)})
        
        time.sleep(2) # Wait 2 seconds between events

if __name__ == "__main__":
    simulate_traffic()