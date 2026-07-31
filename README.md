# DocuSign Master Service

An enterprise-grade microservice built with **Python 3.12+**, **FastAPI**, **PostgreSQL**, **MinIO**, and **Docker** for managing document signing workflows, template processing, OAuth JWT authentication, envelope lifecycle operations, database persistence, and DocuSign Connect webhooks.

---

## 🏗 Directory Architecture

```
.
├── .env.example                       # Environment configuration template
├── .gitignore                         # Git ignore rules for Python & Docker
├── Dockerfile                         # Python 3.12-slim multi-stage container build
├── docker-compose.yml                 # Service composition (App, PostgreSQL, MinIO)
├── pyproject.toml                     # Python package configuration
├── requirements.txt                   # FastAPI & service dependencies
├── README.md                          # Service documentation
├── PRD.md                             # Product Requirements Document
└── app/
    ├── main.py                        # FastAPI application entrypoint
    ├── core/                          # App configuration & security
    │   ├── config.py                  # Pydantic Settings configuration
    │   ├── logging.py                 # Structured logging setup
    │   └── security.py                # X-API-Key inbound authorization
    ├── api/                           # API routing and endpoint handlers
    │   └── v1/
    │       ├── router.py              # API v1 aggregator
    │       └── endpoints/
    │           ├── health.py          # Health check endpoint
    │           ├── auth.py            # DocuSign OAuth status & token endpoints
    │           ├── envelopes.py       # Envelope extraction, lifecycle & DB query endpoints
    │           └── webhooks.py        # DocuSign Connect webhook receiver & audit log query
    ├── db/                            # Async SQLAlchemy 2.0 & PostgreSQL layer
    │   ├── base.py                    # DeclarativeBase model class
    │   ├── session.py                 # Async engine & sessionmaker
    │   ├── checkpoint_repository.py   # Checkpoint storage engine
    │   └── repositories/
    │       ├── envelope_repository.py # Envelope DB repository
    │       └── webhook_repository.py  # Webhook audit log repository
    ├── models/                        # SQLAlchemy ORM Models
    │   ├── envelope.py                # EnvelopeDB model
    │   ├── webhook_event.py           # WebhookEventDB model
    │   └── sync_checkpoint.py         # SyncCheckpointDB model
    ├── schemas/                       # Pydantic Schemas
    │   ├── auth.py                    # Auth response models
    │   ├── envelope.py                # Envelope, creation, recipient view & sync schemas
    │   └── webhook.py                 # Webhook event response models
    ├── services/                      # Core business services
    │   ├── docusign_auth.py           # OAuth 2.0 JWT Grant Auth Service
    │   ├── envelope_service.py        # Envelope extraction, lifecycle & DB persistence engine
    │   └── webhook_service.py         # DocuSign Connect webhook & HMAC audit engine
    └── storage/                       # MinIO object storage
        └── minio_client.py            # MinIO S3 document storage client
```

---

## 🚀 Getting Started

### 1. Prerequisites
- **Python 3.12+**
- **Docker & Docker Compose**

### 2. Run with Docker Compose
```bash
docker compose up --build -d
```

Check health status:
```bash
curl http://localhost:8000/api/health
```

### 3. Running Tests
Run complete test suite across all modules:
```bash
python -m unittest discover tests
```

---

## 📄 REST API Reference

### Health
- `GET /api/health` - Service health status check
- `GET /api/v1/health` - API V1 service health status check

### Authentication (`/api/v1/auth`)
- `GET /api/v1/auth/status` - Diagnostic status of DocuSign OAuth credentials and cached token
- `POST /api/v1/auth/token` - Fetch/refresh DocuSign Bearer token (Header: `X-API-Key: <API_SERVICE_KEY>`)

### Envelope Operations & Persistence (`/api/v1/envelopes`)
- `POST /api/v1/envelopes` - Create and send a new envelope (from template or document upload)
- `POST /api/v1/envelopes/sync` - Initiate envelope synchronization with pagination & incremental sync
- `GET /api/v1/envelopes/sync/status` - Get current envelope synchronization checkpoint status
- `GET /api/v1/envelopes/db/list` - Query stored envelopes from database with pagination and status filters
- `GET /api/v1/envelopes/{envelope_id}` - Fetch single envelope details by ID
- `POST /api/v1/envelopes/{envelope_id}/views/recipient` - Generate embedded signing Recipient View URL
- `POST /api/v1/envelopes/{envelope_id}/void` - Void an active envelope with mandatory reason
- `POST /api/v1/envelopes/{envelope_id}/resend` - Resend reminder notifications to pending signers
- `GET /api/v1/envelopes/{envelope_id}/documents/combined` - Stream combined signed PDF document
- `GET /api/v1/envelopes/{envelope_id}/documents/certificate` - Stream Certificate of Completion (CoC) PDF

### Webhooks (`/api/v1/webhooks`)
- `POST /api/v1/webhooks/docusign` - DocuSign Connect notification listener (Header: `x-docusign-signature-1: <HMAC_SIG>`)
- `GET /api/v1/webhooks/logs` - Query logged webhook event audit records from database
