# Architecture

## Overview

The system has three Dockerized services:

1. `ui` (React + Vite)
2. `api` (FastAPI)
3. `db` (PostgreSQL)

## Flow

1. User logs in from the React login page.
2. React calls `POST /auth/login` on FastAPI.
3. FastAPI validates credentials and returns a static bearer token.
4. User opens the create modal and submits company inputs.
5. React calls `POST /companies/create` with bearer token.
6. FastAPI calls Gemini model (`gemini-2.5-flash`) and receives generated company intelligence.
7. FastAPI normalizes summaries to 5 short bullet points and persists the record in PostgreSQL.
8. React calls `GET /companies/history` and renders the full history list below the Create button.

## Data Model

Table: `company_runs`

- `id` (primary key)
- `company_name` (string)
- `hq_info` (string)
- `website` (string)
- `main_summary` (JSON array of strings)
- `competitors` (JSON array of objects with `name` and `summary`)
- `created_at` (timestamp)

## API Endpoints

- `POST /auth/login` - login with hardcoded credentials
- `GET /companies/history` - fetch persisted company history (auth required)
- `POST /companies/create` - generate and store company insights (auth required)
- `GET /health` - service health check
- Swagger UI: `/docs`
