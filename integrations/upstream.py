import os
import requests

def fetch_tickets():
    url = os.getenv("UPSTREAM_TICKETS_URL")
    if not url:
        raise RuntimeError("UPSTREAM_TICKETS_URL is not configured.")
    headers = {}
    token = os.getenv("UPSTREAM_API_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        payload = response.json()
    except (requests.RequestException, ValueError) as exc:
        raise ValueError("Could not read tickets from the upstream service.") from exc
    if isinstance(payload, dict):
        payload = payload.get("tickets", [])
    if not isinstance(payload, list):
        raise ValueError("The upstream response must contain a list of tickets.")
    return payload
