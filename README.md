# Support Ticket Integration Platform

A Flask application that pulls support tickets from an upstream REST endpoint,
stores a normalized copy in MySQL, and displays a searchable ticket queue. A
scikit-learn model suggests a priority label; agents can change it before saving.

## Run locally

- Python 3.11 or newer
- MySQL 8
- `pip install -r requirements.txt`
- Copy `.env.example` to `.env` and set `DATABASE_URL`.
- `python app.py`, then open `http://localhost:5000`.

If `DATABASE_URL` is not set, the app uses a local SQLite database for a quick demo.
The MySQL schema is created on startup for this small example.

## Upstream integration

Set `UPSTREAM_TICKETS_URL` to a JSON endpoint returning either a list of tickets or
an object with a `tickets` list. Each item should include `external_id`, `subject`,
`description`, and optionally `customer`, `created_at`, and `status`.

## Routes

- `GET /api/tickets` - list tickets, optionally filtered by `priority` or `status`.
- `POST /api/sync` - fetch and upsert tickets from the upstream service.
- `PATCH /api/tickets/{id}` - update priority, status, or assigned agent.
- `GET /health` - service health.

The classifier is a baseline TF-IDF + Logistic Regression model. It uses a small
starter dataset in `data/training_tickets.csv`; replace it with reviewed labels before
using it for real support operations.


## CI and deployment

GitHub Actions runs the pytest suite on pushes and pull requests. The Dockerfile is
suitable for Cloud Run; configure Cloud SQL and secrets through the service settings.
See `docs/cloud-run.md` and `docs/release-checklist.md`.
