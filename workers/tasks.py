import os
import json
import redis
from celery import Celery
from database import SessionLocal, EventLog, SecurityAlert
import datetime

# Infrastructure Clients
redis_client = redis.Redis(host="redis", port=6379, db=0, decode_responses=True)
app = Celery("sentinel_workers", broker=os.getenv("CELERY_BROKER_URL"))
WORKER_MODE = os.getenv("WORKER_MODE", "AUDIT")
if WORKER_MODE == "AUDIT":

    @app.task(name="tasks.process_event")
    def audit_event(event_data):
        """The Librarian: Archives every event to Postgres for audit trails."""
        print("--- Audit Worker Logic Running ---")
        try:
            db = SessionLocal()
            new_log = EventLog(
                event_type=event_data["event_type"],
                source_service=event_data["source_service"],
                payload=event_data["payload"],
            )
            db.add(new_log)
            db.commit()
            print(f" [DB] Event {event_data['event_type']} successfully archived.")
        except Exception as e:
            print(f" [ERROR] Database write failed: {e}")
            db.rollback()
        finally:
            db.close()
        return True

else:

    @app.task(name="tasks.process_event")
    def analyze_security(event_data):
        """The Detective: Implements Brute Force Detection logic."""
        print("--- Security Worker Logic Running ---")
        if event_data.get("event_type") != "auth_failure":
            return "Skipped: Not a security event"

        payload = event_data.get("payload", {})
        ip = payload.get("ip", "unknown")
        user = payload.get("user", "unknown")

        # 1. Use Redis as a high-speed counter (Sliding Window)
        # Key: "brute_force:192.168.1.1", Expires in 60 seconds
        redis_key = f"brute_force:{ip}"
        attempts = redis_client.incr(redis_key)
        if attempts == 1:
            redis_client.expire(redis_key, 60)

        # 2. Threshold Check: 5 failures in 60 seconds
        if attempts >= 5:
            print(f" [SECURITY ALERT] Brute force detected from IP: {ip}")

            # Persist the alert to Postgres
            db = SessionLocal()
            alert = SecurityAlert(
                alert_type="BRUTE_FORCE_DETECTED",
                description=f"IP {ip} failed login 5+ times in 60s.",
                metadata_json={"ip": ip, "target_user": user},
            )
            db.add(alert)
            db.commit()
            db.close()

            # 3. Shout to the Dashboard via Redis Pub/Sub
            broadcast_payload = {
                "type": "SECURITY_CRITICAL",
                "message": f"IP {ip} blocked for suspicious activity.",
                "timestamp": str(datetime.datetime.now(datetime.UTC)),
            }
            redis_client.publish("sentinel_live_updates", json.dumps(broadcast_payload))

        return f"Processed attempt {attempts} for IP {ip}"


# Routing of the tasks
app.conf.task_queues = {
    "audit_queue": {
        "exchange": "sentinel_events",
        "exchange_type": "topic",
        "routing_key": "event.#",  # Receives EVERYTHING
    },
    "security_queue": {
        "exchange": "sentinel_events",
        "exchange_type": "topic",
        "routing_key": "event.auth_failure",  # Receives ONLY auth failures
    },
}

# Ensure Celery uses the defined queues
app.conf.task_default_queue = "audit_queue"
