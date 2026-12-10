import pytest
from app import create_app, db
from models import Ticket

@pytest.fixture
def client():
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite://"})
    with app.test_client() as client:
        with app.app_context():
            db.drop_all()
            db.create_all()
            db.session.add(Ticket(external_id="SUP-1", subject="Login not working",
                                  customer="Example Co", priority="high"))
            db.session.commit()
        yield client
        with app.app_context():
            db.session.remove()
            db.drop_all()

def test_health(client):
    assert client.get("/health").json == {"status": "ok"}

def test_ticket_list_can_filter_by_priority(client):
    response = client.get("/api/tickets?priority=high")
    assert response.status_code == 200
    assert len(response.json) == 1
    assert response.json[0]["external_id"] == "SUP-1"

def test_ticket_priority_validation(client):
    response = client.patch("/api/tickets/1", json={"priority": "urgent"})
    assert response.status_code == 400

def test_agent_can_update_status(client):
    response = client.patch("/api/tickets/1", json={"status": "resolved"})
    assert response.status_code == 200
    assert response.json["status"] == "resolved"


def test_unknown_ticket_returns_404(client):
    response = client.patch("/api/tickets/999", json={"status": "resolved"})
    assert response.status_code == 404
