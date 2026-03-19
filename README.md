# Sentinel: Distributed Event-Driven Security System

Sentinel is a high-performance backend architecture designed to ingest, audit, and analyze system events in real-time. It demonstrates a decoupled, microservices-oriented approach using **FastAPI**, **RabbitMQ**, **Celery**, and **Redis**.

## 🚀 The Architecture
The project is built on the "Dumb Pipe" principle to ensure maximum scalability and decoupling:

- **Ingress API (FastAPI):** A lightweight entry point that accepts events and pushes them to RabbitMQ.
- **RabbitMQ (Topic Exchange):** Acts as the central nervous system, routing events to specific queues based on patterns (e.g., `event.#` vs `event.auth_failure`).
- **Celery Workers:** - **Audit Worker:** Consumes all events and persists them to **PostgreSQL**.
    - **Security Worker:** Analyzes specific auth failures for brute-force patterns using **Redis** for rate limiting.
- **WebSocket Gateway:** A dedicated FastAPI service that broadcasts security alerts to the frontend in real-time via Redis Pub/Sub.

## 🛠️ Tech Stack
- **Backend:** Python (FastAPI, Celery, Pika)
- **Database:** PostgreSQL (SQLAlchemy)
- **Caching/Real-time:** Redis
- **Message Broker:** RabbitMQ
- **Infrastructure:** Docker & Docker Compose

## 🚦 Getting Started

1. **Clone the repository:**
   ```bash
   git clone <your-repo-url>
   cd sentinel
   ```
2. **Configure Environment:**
   - Create a ```.env``` file in the root directory (refer to ```.env.example```).

3. **Spin up the environment:**
   ```bash
   docker-compose up --build
   ```   
4. **Simulate Traffic:**
   ```bash
   python scripts/simulate_events.py
   ```  

## 🔒 Security Logic
the system implements a sliding-window brute force detection logic. If an IP fails to authenticate 5 times within 60 seconds, a SECURITY_CRITICAL alert is generated, persisted to the database, and broadcasted via WebSockets.


