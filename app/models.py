from datetime import datetime
from app import db


class GuestSession(db.Model):
    __tablename__ = "guest_sessions"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), nullable=False, index=True)
    mac_address = db.Column(db.String(17), nullable=False)
    ap_mac = db.Column(db.String(17))
    ssid = db.Column(db.String(255))
    original_url = db.Column(db.String(1024))
    authorized = db.Column(db.Boolean, default=False, nullable=False)
    authorized_at = db.Column(db.DateTime)
    error_message = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<GuestSession {self.email} mac={self.mac_address}>"
