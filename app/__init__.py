import os
from flask import Flask
from config import config
from app.extensions import db, jwt, bcrypt, cors


def create_app(config_name=None):
    if config_name is None:
        config_name = os.getenv("FLASK_ENV", "development")

    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Init extensions
    db.init_app(app)
    jwt.init_app(app)
    bcrypt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": "*"}})

    # Register blueprints
    from app.routes.auth import auth_bp
    from app.routes.debate import debate_bp
    from app.routes.leaderboard import leaderboard_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.admin import admin_bp
    from app.routes.share import share_bp
    from app.routes.pages import pages_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(debate_bp, url_prefix="/api/debate")
    app.register_blueprint(leaderboard_bp, url_prefix="/api/leaderboard")
    app.register_blueprint(dashboard_bp, url_prefix="/api/dashboard")
    app.register_blueprint(admin_bp, url_prefix="/api/admin")
    app.register_blueprint(share_bp, url_prefix="/api/share")
    app.register_blueprint(pages_bp)

    # Create tables and seed admin
    with app.app_context():
        db.create_all()
        _seed_admin(app)

    return app


def _seed_admin(app):
    from app.models.user import User
    from app.extensions import bcrypt as _bcrypt
    admin_email = app.config.get("ADMIN_EMAIL")
    if not User.query.filter_by(email=admin_email).first():
        pw = _bcrypt.generate_password_hash(
            app.config.get("ADMIN_PASSWORD")
        ).decode("utf-8")
        admin = User(
            name="Admin",
            email=admin_email,
            password_hash=pw,
            role="admin"
        )
        db.session.add(admin)
        db.session.commit()
