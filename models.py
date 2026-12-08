from datetime import datetime, timezone
from app import db

class Ticket(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    external_id = db.Column(db.String(100), unique=True, nullable=False)
    subject = db.Column(db.String(250), nullable=False)
    description = db.Column(db.Text, default="")
    customer = db.Column(db.String(160), default="Unknown")
    upstream_status = db.Column(db.String(40), default="open")
    priority = db.Column(db.String(10), default="medium")
    status = db.Column(db.String(20), default="open")
    assigned_to = db.Column(db.String(100), default="")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                            onupdate=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            "id": self.id, "external_id": self.external_id, "subject": self.subject,
            "description": self.description, "customer": self.customer,
            "upstream_status": self.upstream_status, "priority": self.priority,
            "status": self.status, "assigned_to": self.assigned_to,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
