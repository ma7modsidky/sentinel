import json
import pika
import uuid    
from fastapi import FastAPI, HTTPException, status
from schemas import SentinelEvent
from fastapi.encoders import jsonable_encoder

app = FastAPI(title="Sentinel Ingress API")

# RabbitMQ Connection Setup
def get_rabbitmq_channel():
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host='rabbitmq')
    )
    channel = connection.channel()
    # CHANGE: Add durable=True to match Celery's declaration
    channel.exchange_declare(
        exchange='sentinel_events', 
        exchange_type='topic', 
        durable=True  # This MUST be True
    )
    return channel

@app.post("/ingest", status_code=status.HTTP_202_ACCEPTED)
async def ingest_event(event: SentinelEvent):
    try:
        channel = get_rabbitmq_channel()
        # Determine routing key based on event type (e.g., security.auth_failure)
        routing_key = f"event.{event.event_type}"
        event_data = jsonable_encoder(event)
        celery_message = {
            "task": "tasks.process_event",
            "args": [event_data], # Wrapped in a list for Celery
            "kwargs": {},
            "id": str(uuid.uuid4())
        }
        print(celery_message)
        channel.basic_publish(  
            exchange='sentinel_events',
            routing_key=routing_key,
            body=json.dumps(celery_message),
            properties=pika.BasicProperties(
                content_type='application/json',
                delivery_mode=2,  # Make message persistent
            )
        )
        # Always close the connection in a "dumb pipe" to prevent memory leaks
        channel.connection.close()
        return {"status": "accepted", "message_id": event.event_type}
    except Exception as e:
        print(f"CRITICAL ERROR: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Broker Error: {str(e)}")