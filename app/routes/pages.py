from flask import Blueprint, render_template, redirect, url_for

pages_bp = Blueprint("pages", __name__)


@pages_bp.route("/")
def index():
    return render_template("index.html")


@pages_bp.route("/login")
def login():
    return render_template("auth/login.html")


@pages_bp.route("/register")
def register():
    return render_template("auth/register.html")


@pages_bp.route("/debate/topics")
def topics():
    return render_template("debate/topics.html")


@pages_bp.route("/debate/arena")
def arena():
    return render_template("debate/arena.html")


@pages_bp.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


@pages_bp.route("/leaderboard")
def leaderboard():
    return render_template("leaderboard.html")


@pages_bp.route("/profile")
def profile():
    return render_template("profile.html")


@pages_bp.route("/admin")
def admin_panel():
    return render_template("admin/panel.html")


@pages_bp.route("/share/<int:debate_id>")
def share(debate_id):
    return render_template("share.html", debate_id=debate_id)
