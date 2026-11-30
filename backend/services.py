
import secrets
from datetime import datetime, timedelta, timezone
from .extensions import db
from .models import Department, Cluster, Complaint


DEPARTMENT_NAMES = [
    "Electricity",
    "Water Supply",
    "Roads",
    "Sanitation and Drainage",
    "Garbage Collection",
    "Public Health",
]


def to_utc(value):
    """Convert a datetime to a timezone-aware UTC datetime."""
    if value is None:
        return datetime.now(timezone.utc)

    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)

    return value.astimezone(timezone.utc)


def find_department(name):
    return Department.query.filter_by(name=name).first()


def make_public_id():
    return "JSC-" + secrets.token_hex(4).upper()


def calculate_priority(cluster):
    complaints = cluster.complaints
    count = len(complaints)

    dates = [to_utc(c.created_at) for c in complaints]

    oldest = min(dates) if dates else datetime.now(timezone.utc)

    age_days = max(
        0,
        (datetime.now(timezone.utc) - oldest).total_seconds() / 86400
    )

    # Severity contributes up to 60, complaint volume up to 25, age up to 15.
    score = (
        (cluster.severity * 12)
        + min(count * 5, 25)
        + min(int(age_days * 2), 15)
    )

    cluster.priority_score = min(100, score)


def attach_to_cluster(complaint):
    cutoff = datetime.now(timezone.utc) - timedelta(days=7)

    possible = Cluster.query.filter_by(
        department_id=complaint.department_id,
        issue_type=complaint.issue_type,
        area=complaint.area,
    ).filter(
        Cluster.status != "Resolved"
    ).order_by(
        Cluster.created_at.desc()
    ).all()

    cluster = None

    for item in possible:
        created = to_utc(item.created_at)

        if created >= cutoff:
            cluster = item
            break

    if cluster is None:
        cluster = Cluster(
            department_id=complaint.department_id,
            issue_type=complaint.issue_type,
            area=complaint.area,
            summary=complaint.summary,
            severity=complaint.severity,
            status="Pending",
        )

        db.session.add(cluster)
        db.session.flush()

    else:
        if complaint.severity > cluster.severity:
            cluster.severity = complaint.severity

        if len(cluster.summary) < 20:
            cluster.summary = complaint.summary

    complaint.cluster = cluster
    complaint.status = cluster.status

    db.session.flush()

    calculate_priority(cluster)

    return cluster


def complaint_public_dict(complaint):
    return {
        "public_id": complaint.public_id,
        "status": complaint.status,
        "department": complaint.department.name,
        "issue_type": complaint.issue_type,
        "summary": complaint.summary,
        "area": complaint.area,
        "ward_number": complaint.ward_number,
        "created_at": complaint.created_at.isoformat(),
        "cluster_id": complaint.cluster_id,
        "needs_review": complaint.needs_review,
    }


def cluster_dict(cluster, include_complaints=False):
    result = {
        "id": cluster.id,
        "department": cluster.department.name,
        "department_id": cluster.department_id,
        "issue_type": cluster.issue_type,
        "area": cluster.area,
        "summary": cluster.summary,
        "severity": cluster.severity,
        "priority_score": cluster.priority_score,
        "status": cluster.status,
        "complaint_count": len(cluster.complaints),
        "created_at": cluster.created_at.isoformat(),
    }

    if include_complaints:
        result["complaints"] = [
            {
                "id": c.id,
                "public_id": c.public_id,
                "resident_name": c.resident_name,
                "phone": c.phone,
                "original_text": c.original_text,
                "english_text": c.english_text,
                "needs_review": c.needs_review,
                "created_at": c.created_at.isoformat(),
            }
            for c in cluster.complaints
        ]

    return result
