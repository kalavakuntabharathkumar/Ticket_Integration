# Google Cloud Run deployment

Build the container and deploy it to Cloud Run with a configured `DATABASE_URL`,
`SECRET_KEY`, and `UPSTREAM_TICKETS_URL`. Use Cloud SQL for MySQL and attach the
Cloud SQL connection to the service. Store the upstream API token in Secret Manager
and map it to `UPSTREAM_API_TOKEN`; do not commit credentials to the repository.

Cloud Run instances are stateless, so use Cloud SQL rather than a local SQLite file.
Configure a minimum instance count only if cold-start latency is a real problem.
