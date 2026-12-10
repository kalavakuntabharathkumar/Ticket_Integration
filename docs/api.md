# API usage

Filter tickets with `GET /api/tickets?priority=high&status=open`.

After configuring the upstream URL, run `POST /api/sync` to fetch and upsert the
latest ticket records. The external ID is used as the stable key, so repeating a sync
updates existing rows instead of inserting duplicates.

Update a ticket with `PATCH /api/tickets/1` and a JSON body such as
`{"status":"in_progress","priority":"medium","assigned_to":"agent-2"}`.
