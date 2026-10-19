# Email Consumer

A Python-based NATS JetStream consumer that processes email events in batches and forwards them to an email service.

## Features

- NATS JetStream Pull Consumer
- Batch Processing
- Parallel Processing using ThreadPoolExecutor
- Configurable Worker Threads
- Explicit ACK / NAK
- Automatic Redelivery
- Graceful Shutdown
- Environment Variable Configuration

---

## Project Structure

```
email-consumer/
├── app/
│   ├── clients/
│   ├── consumer/
│   ├── models/
│   ├── services/
│   ├── config.py
│   ├── logger.py
│   └── main.py
├── tests/
├── .env
├── .env.example
├── Dockerfile
├── requirements.txt
└── README.md
```

---

## Installation

Create a virtual environment

```bash
python3 -m venv .venv
```

Activate it

Linux / WSL

```bash
source .venv/bin/activate
```

Windows

```powershell
.venv\Scripts\activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

---

## Configuration

Copy the example configuration

```bash
cp .env.example .env
```

Update values if required.

---

## Environment Variables

| Variable | Default |
|----------|----------|
| NATS_URL | nats://localhost:4222 |
| STREAM_NAME | EMAIL |
| CONSUMER_NAME | email-consumer |
| SUBJECT | email.send |
| EMAIL_SERVICE_URL | http://localhost:3002/api/v1/email/send |
| FRONTEND_URL | http://localhost:3000 |
| EVENT_TEMPLATE_MAP | `{"invite-user":"invite","project-invite":"project-invite"}` |
| FETCH_BATCH_SIZE | 5 |
| WORKER_THREADS | 3 |
| BATCH_TIMEOUT | 20 |
| REQUEST_TIMEOUT | 10 |
| ACK_WAIT_SECONDS | 30 |
| MAX_REDELIVERIES | 5 |
| MAX_ACK_PENDING | 1000 |

### Event → template mapping

`EVENT_TEMPLATE_MAP` maps NATS event `type` to the mail-service template name.
Events may also set `template` + `context` directly; the map is only a fallback.

The consumer POSTs to the general send API:

```json
{
  "to": "user@example.com",
  "template": "project-invite",
  "context": { "...": "..." }
}
```

---

## Run

```bash
python3 -m app.main
```

---

## Consumer Flow

```
Poll Messages
      │
      ▼
Build Batch
      │
      ├── Batch Size Reached
      │
      └── Batch Timeout Reached
              │
              ▼
Parallel Processing
              │
      ┌───────┴────────┐
      │                │
      ▼                ▼
    Success         Failure
      │                │
     ACK             NAK
```

---

## Default Configuration

| Setting | Value |
|----------|-------|
| Batch Size | 5 |
| Worker Threads | 3 |
| Batch Timeout | 20 sec |
| Request Timeout | 10 sec |
| Ack Wait | 30 sec |
| Max Deliveries | 5 |

---
