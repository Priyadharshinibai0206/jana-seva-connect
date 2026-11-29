import csv
import io

from flask import Blueprint, request, jsonify, session, Response, current_app
from sqlalchemy import func
from datetime import datetime, timezone

from .report_service import generate_report_analysis
from .extensions import db
from .models import MunicipalityUser, Cluster, Complaint, StatusHistory, Department
from .auth import admin_required
from .services import cluster_dict


officer_bp = Blueprint("officer", __name__)


@officer_bp.post("/api/officer/login")
def login():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    user = MunicipalityUser.query.filter_by(username=username).first()

    if not user or not user.check_password(password):
        return jsonify({"error": "Incorrect username or password."}), 401

    session.clear()
    session["user_id"] = user.id
    session["username"] = user.username
    session["role"] = user.role

    return jsonify({
        "message": "Login successful.",
        "username": user.username,
        "role": user.role
    })


@officer_bp.post("/api/officer/logout")
def logout():
    session.clear()
    return jsonify({"message": "Logged out."})


@officer_bp.get("/api/officer/me")
@admin_required
def me():
    return jsonify({
        "username": session.get("username"),
        "role": session.get("role")
    })


@officer_bp.get("/api/officer/stats")
@admin_required
def stats():

    departments = [
        {
            "id": d.id,
            "name": d.name,
            "complaint_count": Complaint.query.filter_by(
                department_id=d.id
            ).count(),
        }
        for d in Department.query.order_by(Department.id).all()
    ]

    locality_rows = (
        db.session.query(
            Complaint.area,
            func.count(Complaint.id).label("complaint_count")
        )
        .group_by(Complaint.area)
        .order_by(func.count(Complaint.id).desc())
        .limit(10)
        .all()
    )

    localities = [
        {
            "area": area,
            "complaint_count": count
        }
        for area, count in locality_rows
    ]

    return jsonify({
        "total_complaints": Complaint.query.count(),
        "total_clusters": Cluster.query.count(),
        "pending": Cluster.query.filter_by(status="Pending").count(),
        "in_progress": Cluster.query.filter_by(status="In Progress").count(),
        "resolved": Cluster.query.filter_by(status="Resolved").count(),
        "needs_review": Complaint.query.filter_by(
            needs_review=True
        ).count(),
        "departments": departments,
        "localities": localities,
    })



@officer_bp.get("/api/officer/clusters")
@admin_required
def get_clusters():

    query = Cluster.query

    department_id = request.args.get("department_id")
    status = request.args.get("status")
    area = request.args.get("area")

    if department_id:
        query = query.filter_by(department_id=department_id)

    if status:
        query = query.filter_by(status=status)

    if area:
        query = query.filter(Cluster.area.ilike(f"%{area}%"))

    clusters = query.order_by(
        Cluster.priority_score.desc(),
        Cluster.created_at.asc()
    ).all()

    return jsonify({
        "clusters": [cluster_dict(c) for c in clusters]
    })



@officer_bp.get("/api/officer/clusters/<int:cluster_id>")
@admin_required
def get_cluster(cluster_id):

    cluster = db.session.get(Cluster, cluster_id)

    if not cluster:
        return jsonify({"error": "Cluster not found."}), 404

    return jsonify({
        "cluster": cluster_dict(cluster, include_complaints=True)
    })



@officer_bp.patch("/api/officer/clusters/<int:cluster_id>/status")
@admin_required
def update_cluster_status(cluster_id):

    cluster = db.session.get(Cluster, cluster_id)

    if not cluster:
        return jsonify({"error": "Cluster not found."}), 404

    data = request.get_json(silent=True) or {}

    new_status = data.get("status")
    allowed = ["Pending", "In Progress", "Resolved"]

    if new_status not in allowed:
        return jsonify({
            "error": f"Status must be one of: {', '.join(allowed)}."
        }), 400

    old_status = cluster.status
    cluster.status = new_status

    for complaint in cluster.complaints:
        complaint.status = new_status

    db.session.add(StatusHistory(
        cluster_id=cluster.id,
        old_status=old_status,
        new_status=new_status,
        note=(data.get("note") or "")[:500],
    ))

    db.session.commit()

    return jsonify({
        "message": "Cluster and linked complaints updated.",
        "cluster": cluster_dict(cluster)
    })

@officer_bp.get("/api/officer/clusters/<int:cluster_id>/history")
@admin_required
def get_cluster_history(cluster_id):

    cluster = db.session.get(Cluster, cluster_id)

    if not cluster:
        return jsonify({"error": "Cluster not found."}), 404

    history = (
        StatusHistory.query
        .filter_by(cluster_id=cluster_id)
        .order_by(
            StatusHistory.changed_at.desc(),
            StatusHistory.id.desc()
        )
        .all()
    )

    return jsonify({
        "history": [
            {
                "id": item.id,
                "old_status": item.old_status,
                "new_status": item.new_status,
                "note": item.note,
                "changed_at": item.changed_at.isoformat()
            }
            for item in history
        ]
    })



@officer_bp.patch("/api/officer/complaints/<int:complaint_id>/review")
@admin_required
def mark_reviewed(complaint_id):

    complaint = db.session.get(Complaint, complaint_id)

    if not complaint:
        return jsonify({"error": "Complaint not found."}), 404

    complaint.needs_review = False
    db.session.commit()

    return jsonify({
        "message": "Complaint marked as reviewed."
    })



@officer_bp.get("/api/officer/complaints")
@admin_required
def get_all_complaints():

    query = Complaint.query

    search = request.args.get("search", "").strip()
    department_id = request.args.get("department_id")
    status = request.args.get("status")
    area = request.args.get("area", "").strip()
    cluster_id = request.args.get("cluster_id", "").strip()

    page = max(request.args.get("page", 1, type=int), 1)
    per_page = request.args.get("per_page", 20, type=int)
    per_page = min(max(per_page, 1), 100)

    if department_id:
        query = query.filter_by(department_id=department_id)

    if status:
        query = query.filter_by(status=status)

    if area:
        query = query.filter(Complaint.area.ilike(f"%{area}%"))

    if cluster_id:
        try:
            numeric_cluster_id = int(cluster_id)

            if numeric_cluster_id < 1:
                raise ValueError

            query = query.filter(
                Complaint.cluster_id == numeric_cluster_id
            )

        except ValueError:
            return jsonify({
                "error": "Invalid complaint group ID."
            }), 400

    if search:
        query = query.filter(
            db.or_(
                Complaint.public_id.ilike(f"%{search}%"),
                Complaint.resident_name.ilike(f"%{search}%"),
                Complaint.area.ilike(f"%{search}%"),
                Complaint.original_text.ilike(f"%{search}%"),
                Complaint.issue_type.ilike(f"%{search}%")
            )
        )

    pagination = query.order_by(
        Complaint.created_at.desc()
    ).paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )

    complaints = []

    for c in pagination.items:
        complaints.append({
            "id": c.id,
            "public_id": c.public_id,
            "resident_name": c.resident_name,
            "phone": c.phone,
            "department": c.department.name,
            "department_id": c.department_id,
            "issue_type": c.issue_type,
            "original_text": c.original_text,
            "english_text": c.english_text,
            "area": c.area,
            "ward_number": c.ward_number,
            "pincode": c.pincode,
            "severity": c.severity,
            "status": c.status,
            "needs_review": c.needs_review,
            "cluster_id": c.cluster_id,
            "created_at": c.created_at.isoformat()
        })

    return jsonify({
        "complaints": complaints,
        "pagination": {
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total": pagination.total,
            "pages": pagination.pages,
            "has_next": pagination.has_next,
            "has_prev": pagination.has_prev
        }
    })


@officer_bp.get("/api/officer/reports.csv")
@admin_required
def download_report():

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "Complaint ID",
        "Department",
        "Issue Type",
        "Area",
        "Pincode",
        "Severity",
        "Status",
        "Needs Review",
        "Created At"
    ])

    complaints = Complaint.query.order_by(
        Complaint.created_at.desc()
    ).all()

    for c in complaints:
        writer.writerow([
            c.public_id,
            c.department.name,
            c.issue_type,
            c.area,
            c.pincode,
            c.severity,
            c.status,
            c.needs_review,
            c.created_at.isoformat()
        ])

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=janaseva_report.csv"
        },
    )


def build_ai_report(title, scope, complaints):

    if not complaints:
        return jsonify({
            "error": "No complaints available for this report."
        }), 404

    try:
        content = generate_report_analysis(
            title,
            scope,
            complaints
        )

        return jsonify({
            "title": title,
            "content": content,
            "generated_at": datetime.now(timezone.utc).isoformat(),
        })

    except Exception:
        current_app.logger.exception("AI report generation failed.")

        return jsonify({
            "error": "AI report generation failed. Please check your Groq configuration and try again."
        }), 502


@officer_bp.post("/api/officer/reports/group/<int:cluster_id>")
@admin_required
def generate_group_report(cluster_id):

    cluster = db.session.get(Cluster, cluster_id)

    if not cluster:
        return jsonify({
            "error": "Complaint group not found."
        }), 404

    complaints = Complaint.query.filter_by(
        cluster_id=cluster_id
    ).order_by(Complaint.created_at.asc()).all()

    title = f"{cluster.department.name} - {cluster.issue_type} Group Report"

    scope = (
        f"Department: {cluster.department.name}; "
        f"Issue: {cluster.issue_type}; "
        f"Area: {cluster.area}; "
        f"Group ID: {cluster.id}"
    )

    return build_ai_report(title, scope, complaints)


@officer_bp.post("/api/officer/reports/department/<int:department_id>")
@admin_required
def generate_department_report(department_id):

    department = db.session.get(Department, department_id)

    if not department:
        return jsonify({
            "error": "Department not found."
        }), 404

    complaints = Complaint.query.filter_by(
        department_id=department_id
    ).order_by(Complaint.created_at.asc()).all()

    title = f"{department.name} Department Report"
    scope = f"Department: {department.name}"

    return build_ai_report(title, scope, complaints)
