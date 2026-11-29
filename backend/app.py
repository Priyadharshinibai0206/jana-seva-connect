
from pathlib import Path

from flask import Flask, jsonify, send_from_directory, abort
from flask_cors import CORS

from .config import Config
from .extensions import db
from .models import Department, MunicipalityUser
from .services import DEPARTMENT_NAMES
from .citizen import citizen_bp
from .officer import officer_bp


PROJECT_ROOT = Path(__file__).resolve().parent.parent
FRONTEND_DIST = PROJECT_ROOT / "frontend" / "dist"


def seed_database(app):
    with app.app_context():
        db.create_all()

        for name in DEPARTMENT_NAMES:
            if not Department.query.filter_by(name=name).first():
                db.session.add(Department(name=name))

        user = MunicipalityUser.query.filter_by(
            username=app.config["DEMO_USERNAME"]
        ).first()

        if not user:
            user = MunicipalityUser(
                username=app.config["DEMO_USERNAME"],
                role="admin",
            )
            user.set_password(app.config["DEMO_PASSWORD"])
            db.session.add(user)

        db.session.commit()


def create_app():
    app = Flask(
        __name__,
        static_folder=str(FRONTEND_DIST / "assets"),
        static_url_path="/assets",
    )

    app.config.from_object(Config)

    CORS(
        app,
        supports_credentials=True,
        origins=[
            "http://localhost:5173",
            "http://127.0.0.1:5173",
        ],
    )

    db.init_app(app)

    app.register_blueprint(citizen_bp)
    app.register_blueprint(officer_bp)

    @app.get("/api/health")
    def health():
        return jsonify({
            "status": "ok",
            "service": "Jana Seva Connect API",
        })

    if FRONTEND_DIST.exists():

        @app.get("/")
        def serve_frontend():
            return send_from_directory(FRONTEND_DIST, "index.html")

        @app.get("/<path:path>")
        def serve_vue_routes(path):
            if path == "api" or path.startswith("api/"):
                abort(404)

            requested_file = FRONTEND_DIST / path

            if requested_file.is_file():
                return send_from_directory(FRONTEND_DIST, path)

            return send_from_directory(FRONTEND_DIST, "index.html")

    seed_database(app)

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
