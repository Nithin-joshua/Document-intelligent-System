# AI Document Intelligence Platform

An enterprise-grade Intelligent Document Processing (IDP) platform designed to classify, ingest, extract, validate, and search any business document (invoices, receipts, passports, resumes, utility bills, contracts, and custom forms) using dynamic AI templates, structured JSON schemas, and rule-based validation profiles.

## Table of Contents
- [System Architecture](#system-architecture)
- [Core Capabilities](#core-capabilities)
- [Technology Stack](#technology-stack)
- [Directory Structure](#directory-structure)
- [Local Deployment](#local-deployment)
- [API Reference](#api-reference)

## System Architecture

```mermaid
graph TD
    UI[Next.js Frontend] <--> |REST API| API[FastAPI Backend]
    API <--> |SQLAlchemy| DB[(PostgreSQL Database)]
    API --> |Docling / RapidOCR + Groq / Gemini| AI[AI Extraction & Classification]
    API --> |Dynamic Rule Profiles| VAL[Validation Engine]
    API --> |Immutable Logs| AUDIT[Audit Service]
```

## Core Capabilities

- **Multi-Type Document Classification:** Auto-categorizes incoming documents (PDF, JPG, PNG, TIFF, BMP) into target profiles using LLM-driven keyword and context matching.
- **Dynamic Prompt Templates & Schemas:** Extraction prompts and output JSON schemas are configurable per document type. Fields like `passport_number` or `candidate_name` are extracted alongside field-level confidence ratings.
- **Generic Validation Engine:** Executes customizable validation checks (required fields, regex pattern checks, and numeric bounds) tailored to each document type profile.
- **Confidence-Score-Based Routing:** Documents with average confidence scores falling below the defined threshold are routed to the **Review Queue** for human verification.
- **Interactive Review Interface:** Enables users to edit extracted values side-by-side with raw OCR text, trigger re-validations, and perform bulk workflow decisions (Approve / Reject).
- **Immutable Audit Logging:** Captures all ingestion metrics, state transitions, and manual user corrections ensuring a persistent and compliant audit trail.

## Technology Stack

**Backend**
- **Framework:** FastAPI (Python 3.10)
- **Database ORM:** SQLAlchemy + Alembic
- **AI & OCR:** RapidOCR, Docling, Groq LLM API, Google Gemini API

**Frontend**
- **Framework:** Next.js 14 (React 18 App Router)
- **Language:** TypeScript
- **Styling:** Tailwind CSS

**Infrastructure**
- **Containerization:** Docker & Docker Compose
- **Database:** PostgreSQL 16

## Directory Structure

- `backend/` - Contains the FastAPI application, database schemas, dynamic models, AI extraction service, validation pipeline, and unit tests.
- `frontend/` - Next.js web application containing the ingestion upload center, document dashboard, field editing forms, and template configuration tabs.
- `docker-compose.yml` - Docker compose infrastructure orchestration for backend and database services.

## Local Deployment

### Prerequisites
- Docker and Docker Compose
- Python 3.10+ and Node.js 20+ (for local development outside containers)

### Installation Steps

1. **Configure Environment Variables**
   Initialize your `.env` configuration file:
   ```bash
   cp .env.example .env
   ```
   Add your respective LLM API keys (e.g. `GROQ_API_KEY`, `GEMINI_API_KEY`) to enable the AI extraction engine.

2. **Provision Infrastructure**
   Build and start the application containers:
   ```bash
   docker compose up --build -d
   ```

3. **Verify Deployment**
   Access the local instances via:
   - **Frontend UI Application:** http://localhost:3000
   - **Backend API Docs:** http://localhost:8000/docs

4. **Database Seeding**
   Initialize the PostgreSQL tables and populate them with the default document type profiles (Invoice, Receipt, Passport, Resume) and sample documents:
   ```bash
   docker compose exec backend python -m app.seed.seed_db
   ```

## API Reference

### Document Ingestion & Extraction

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/documents/upload` | Ingests a file, performs OCR, classifies type, extracts fields via active template, validates, and stores document. |
| `GET` | `/documents/` | Retrieves all ingested documents with filters for status and document type. |
| `GET` | `/documents/{id}` | Fetches details for a single document including raw text, JSON data, and validation errors. |
| `PUT` | `/documents/{id}` | Updates extracted fields or validation results (typically after human correction). |
| `GET` | `/documents/statistics` | Aggregates system metrics (processing volume, type distribution, confidence, review queue count). |

### Extraction Configurations (Document Types)

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/document-types/` | Retrieves all registered document type configurations. |
| `POST` | `/document-types/` | Creates a new document type configuration (prompt template, JSON schema, validation rules). |
| `PUT` | `/document-types/{id}` | Updates extraction prompt template or validation rules for a specific document type. |
| `DELETE` | `/document-types/{id}` | Deletes a document type configuration. |

### System Auditing

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/audit-logs/` | Fetches a paginated history of all system events. |
| `GET` | `/audit-logs/document/{document_id}` | Fetches the complete, chronological edit history for a specific document. |

---

## License

Distributed under the MIT License. See the `LICENSE` file for more details.
