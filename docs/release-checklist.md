# Release checklist

- Run `pytest -q`.
- Confirm Cloud Run environment variables are set.
- Confirm Cloud SQL connectivity from the deployed revision.
- Check `/health` after deployment.
- Trigger a small upstream sync and verify created/updated counts.
- Confirm an agent can update a ticket from the dashboard.
- Review logs for upstream timeouts or malformed responses.
