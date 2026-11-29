from flask import Blueprint, request, jsonify, current_app
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from .extensions import db
from .models import Department, Complaint, StatusHistory
from .ai_service import analyze_complaint, transcribe_audio
from .services import (
    DEPARTMENT_NAMES, find_department, make_public_id,
    attach_to_cluster, complaint_public_dict
)

citizen_bp = Blueprint("citizen", __name__)


def preview_serializer():
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt="janaseva-preview")


@citizen_bp.get("/api/meta")
def meta():
    return jsonify({
        "departments": DEPARTMENT_NAMES,
        "languages": [
            {"code": "en", "label": "English"},
            {"code": "ta", "label": "Tamil / Tanglish"},
            {"code": "hi", "label": "Hindi / Hinglish"},
            {"code": "auto", "label": "Auto detect"},
        ],
    })


@citizen_bp.post("/api/voice/transcribe")
def voice_transcribe():
    if "audio" not in request.files:
        return jsonify({"error": "Please attach an audio file using the 'audio' field."}), 400

    audio = request.files["audio"]
    if not audio.filename:
        return jsonify({"error": "Audio filename is missing."}), 400

    language = request.form.get("language", "auto").lower()
    try:
        text = transcribe_audio(audio, audio.filename, language)
        return jsonify({"transcript": text})
    except RuntimeError as error:
        return jsonify({"error": str(error)}), 503
    except Exception:
        return jsonify({"error": "Could not transcribe this audio. Please try again or type your complaint."}), 502


@citizen_bp.post("/api/complaints/preview")
def complaint_preview():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    language = (data.get("language") or "auto").lower()

    if len(text) < 8:
        return jsonify({"error": "Please enter a little more detail about the complaint."}), 400
    if len(text) > 5000:
        return jsonify({"error": "Complaint text must be 5000 characters or fewer."}), 400

    analysis = analyze_complaint(text, language)
    department = find_department(analysis["department"])
    if not department:
        return jsonify({"error": "Could not identify a department. Please try again."}), 500

    token = preview_serializer().dumps({
        "text": text,
        "language": language,
        "analysis": analysis,
    })

    return jsonify({
        "preview_token": token,
        "original_text": text,
        "english_translation": analysis["english_translation"],
        "department": analysis["department"],
        "issue_type": analysis["issue_type"],
        "severity": analysis["severity"],
        "summary": analysis["summary"],
        "needs_review": analysis["needs_review"],
        "ai_used": analysis["ai_used"],
    })


@citizen_bp.post("/api/complaints")
def submit_complaint():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    phone = (data.get("phone") or "").strip()
    area = (data.get("area") or "").strip()
    ward_number = (data.get("ward_number") or "").strip()
    pincode = (data.get("pincode") or "").strip()
    token = data.get("preview_token") or ""

    if not name or not phone or not area or not ward_number or not pincode or not token:
        return jsonify({
        "error": "Name, phone number, area, ward number, pincode and preview token are required."
    }), 400
    if len(pincode) != 6 or not pincode.isdigit():
        return jsonify({"error": "Please enter a valid 6-digit pincode."}), 400

    try:
        preview = preview_serializer().loads(token, max_age=1800)
    except SignatureExpired:
        return jsonify({"error": "Your preview expired. Please analyse the complaint again."}), 400
    except BadSignature:
        return jsonify({"error": "Invalid preview. Please analyse the complaint again."}), 400

    analysis = preview["analysis"]
    department = find_department(analysis["department"])
    complaint = Complaint(
        public_id=make_public_id(),
        resident_name=name,
        phone=phone or None,
        original_text=preview["text"],
        english_text=analysis.get("english_translation"),
        language=preview["language"],
        department_id=department.id,
        issue_type=analysis["issue_type"],
        severity=analysis["severity"],
        summary=analysis["summary"],
        area=area,
        ward_number=ward_number,
        pincode=pincode,
        needs_review=analysis["needs_review"],
    )

    db.session.add(complaint)
    db.session.flush()
    cluster = attach_to_cluster(complaint)
    db.session.commit()

    return jsonify({
        "message": "Complaint submitted successfully.",
        "complaint": complaint_public_dict(complaint),
        "cluster_id": cluster.id,
    }), 201


@citizen_bp.get("/api/complaints/<public_id>")
def track_complaint(public_id):
    complaint = Complaint.query.filter_by(
        public_id=public_id.upper()
    ).first()

    if not complaint:
        return jsonify({"error": "Complaint ID not found."}), 404

    history = []

    if complaint.cluster_id:
        history_records = (
            StatusHistory.query
            .filter_by(cluster_id=complaint.cluster_id)
            .order_by(
                StatusHistory.changed_at.asc(),
                StatusHistory.id.asc()
            )
            .all()
        )

        history = [
            {
                "id": item.id,
                "old_status": item.old_status,
                "new_status": item.new_status,
                "note": item.note,
                "changed_at": (
                    item.changed_at.isoformat()
                    if item.changed_at else None
                )
            }
            for item in history_records
        ]

    return jsonify({
        "complaint": complaint_public_dict(complaint),
        "status_history": history
    })