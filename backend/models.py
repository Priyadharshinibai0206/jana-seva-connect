from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from .extensions import db


def utc_now():
    return datetime.now(timezone.utc)


class Department(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)


class MunicipalityUser(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default="admin", nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Cluster(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    department_id = db.Column(db.Integer, db.ForeignKey("department.id"), nullable=False)
    issue_type = db.Column(db.String(100), nullable=False)
    area = db.Column(db.String(150), nullable=False)
    summary = db.Column(db.String(500), nullable=False)
    severity = db.Column(db.Integer, default=3, nullable=False)
    priority_score = db.Column(db.Integer, default=0, nullable=False)
    status = db.Column(db.String(30), default="Pending", nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = db.Column(db.DateTime(timezone=True), default=utc_now, onupdate=utc_now)

    department = db.relationship("Department")
    complaints = db.relationship("Complaint", back_populates="cluster")


class Complaint(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    public_id = db.Column(db.String(30), unique=True, nullable=False, index=True)

    resident_name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(30))

    original_text = db.Column(db.Text, nullable=False)
    english_text = db.Column(db.Text)
    language = db.Column(db.String(30), default="unknown")

    department_id = db.Column(db.Integer, db.ForeignKey("department.id"), nullable=False)
    issue_type = db.Column(db.String(100), nullable=False)
    severity = db.Column(db.Integer, default=3, nullable=False)
    summary = db.Column(db.String(500), nullable=False)

    area = db.Column(db.String(150), nullable=False)
    pincode = db.Column(db.String(10), nullable=False)
    ward_number = db.Column(db.String(30), nullable=False)

    needs_review = db.Column(db.Boolean, default=False, nullable=False)
    status = db.Column(db.String(30), default="Pending", nullable=False)

    cluster_id = db.Column(db.Integer, db.ForeignKey("cluster.id"))
    created_at = db.Column(db.DateTime(timezone=True), default=utc_now, nullable=False)

    department = db.relationship("Department")
    cluster = db.relationship("Cluster", back_populates="complaints")


class StatusHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    cluster_id = db.Column(db.Integer, db.ForeignKey("cluster.id"), nullable=False)
    old_status = db.Column(db.String(30))
    new_status = db.Column(db.String(30), nullable=False)
    note = db.Column(db.String(500))
    changed_at = db.Column(db.DateTime(timezone=True), default=utc_now, nullable=False)

    cluster = db.relationship("Cluster")
