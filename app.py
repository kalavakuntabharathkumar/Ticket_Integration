import os
from flask import Flask, jsonify, render_template, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func
from triage import predict_priority
from integrations.upstream import fetch_tickets

db = SQLAlchemy()

def create_app(test_config=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "local-only")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", "sqlite:///tickets.db")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    if test_config:
        app.config.update(test_config)
    db.init_app(app)

    from models import Ticket
    with app.app_context():
        db.create_all()

    @app.get("/")
    def dashboard():
        return render_template("index.html")

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"})

    @app.get("/api/tickets")
    def list_tickets():
        query = Ticket.query.order_by(Ticket.updated_at.desc())
        if request.args.get("priority"):
            query = query.filter_by(priority=request.args["priority"])
        if request.args.get("status"):
            query = query.filter_by(status=request.args["status"])
        rows = query.limit(200).all()
        return jsonify([ticket.to_dict() for ticket in rows])

    @app.post("/api/sync")
    def sync_tickets():
        try:
            incoming = fetch_tickets()
        except (ValueError, RuntimeError) as exc:
            return jsonify({"detail": str(exc)}), 502
        created = updated = 0
        for item in incoming:
            external_id = str(item.get("external_id", "")).strip()
            subject = str(item.get("subject", "")).strip()
            if not external_id or not subject:
                continue
            ticket = Ticket.query.filter_by(external_id=external_id).first()
            if ticket is None:
                ticket = Ticket(external_id=external_id, subject=subject)
                db.session.add(ticket)
                created += 1
            else:
                updated += 1
            ticket.subject = subject[:250]
            ticket.description = str(item.get("description", ""))[:5000]
            ticket.customer = str(item.get("customer", "Unknown"))[:160]
            ticket.upstream_status = str(item.get("status", "open"))[:40]
            if not ticket.priority:
                ticket.priority = predict_priority(ticket.subject, ticket.description)
        db.session.commit()
        return jsonify({"created": created, "updated": updated, "received": len(incoming)})

    @app.patch("/api/tickets/<int:ticket_id>")
    def update_ticket(ticket_id):
        ticket = db.session.get(Ticket, ticket_id)
        if ticket is None:
            return jsonify({"detail": "Ticket not found."}), 404
        payload = request.get_json(silent=True) or {}
        if "priority" in payload:
            if payload["priority"] not in {"low", "medium", "high"}:
                return jsonify({"detail": "priority must be low, medium or high."}), 400
            ticket.priority = payload["priority"]
        if "status" in payload:
            if payload["status"] not in {"open", "in_progress", "resolved"}:
                return jsonify({"detail": "Invalid status."}), 400
            ticket.status = payload["status"]
        if "assigned_to" in payload:
            ticket.assigned_to = str(payload["assigned_to"])[:100]
        db.session.commit()
        return jsonify(ticket.to_dict())

    return app

app = create_app()
if __name__ == "__main__":
    app.run(debug=True)
